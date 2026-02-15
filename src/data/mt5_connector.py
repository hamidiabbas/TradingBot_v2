"""
MetaTrader 5 Connection Manager
Handles connection, initialization, and symbol management for MT5.
"""

import MetaTrader5 as mt5
from typing import Optional, List, Dict, Any
from datetime import datetime

from ..core.enums import Timeframe
from ..core.exceptions import (
    MT5Exception, MT5ConnectionError, MT5NotInitializedError,
    MT5SymbolError, MT5TimeframeError
)
from ..core.logger import LoggerMixin
from ..core.config import MT5Config


class MT5Connector(LoggerMixin):
    """
    MetaTrader 5 connection manager.
    Handles initialization, connection, and symbol operations.
    """
    
    # MT5 timeframe mapping
    TIMEFRAME_MAP = {
        Timeframe.M1: mt5.TIMEFRAME_M1,
        Timeframe.M5: mt5.TIMEFRAME_M5,
        Timeframe.M15: mt5.TIMEFRAME_M15,
        Timeframe.M30: mt5.TIMEFRAME_M30,
        Timeframe.H1: mt5.TIMEFRAME_H1,
        Timeframe.H4: mt5.TIMEFRAME_H4,
        Timeframe.D1: mt5.TIMEFRAME_D1,
        Timeframe.W1: mt5.TIMEFRAME_W1,
        Timeframe.MN1: mt5.TIMEFRAME_MN1,
    }
    
    def __init__(self, config: MT5Config):
        """
        Initialize MT5 connector.
        
        Args:
            config: MT5 configuration
        """
        super().__init__()
        self.config = config
        self._connected = False
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize MT5 terminal.
        
        Returns:
            True if successful
            
        Raises:
            MT5ConnectionError: If initialization fails
        """
        try:
            self.logger.info("Initializing MT5...")
            
            # Initialize MT5
            if not mt5.initialize(
                login=self.config.login if self.config.login else None,
                password=self.config.password if self.config.password else None,
                server=self.config.server if self.config.server else None,
                timeout=self.config.timeout,
                portable=self.config.portable
            ):
                error = mt5.last_error()
                raise MT5ConnectionError(
                    f"MT5 initialization failed",
                    {'error_code': error[0], 'error_msg': error[1]}
                )
            
            self._initialized = True
            
            # Get terminal info
            terminal_info = mt5.terminal_info()
            if terminal_info:
                self.logger.info(
                    f"MT5 initialized: {terminal_info.company}, "
                    f"Build {terminal_info.build}"
                )
            
            # Get account info
            account_info = mt5.account_info()
            if account_info:
                self.logger.info(
                    f"Account: {account_info.login}, "
                    f"Balance: {account_info.balance:.2f} {account_info.currency}"
                )
                self._connected = True
            
            return True
            
        except Exception as e:
            self._initialized = False
            self._connected = False
            raise MT5ConnectionError(f"MT5 initialization error: {e}")
    
    def shutdown(self) -> None:
        """Shutdown MT5 connection"""
        if self._initialized:
            mt5.shutdown()
            self._initialized = False
            self._connected = False
            self.logger.info("MT5 connection closed")
    
    def is_connected(self) -> bool:
        """Check if connected to MT5"""
        if not self._initialized:
            return False
        
        # Verify connection by checking terminal info
        terminal_info = mt5.terminal_info()
        return terminal_info is not None
    
    def ensure_initialized(self) -> None:
        """
        Ensure MT5 is initialized.
        
        Raises:
            MT5NotInitializedError: If not initialized
        """
        if not self._initialized:
            raise MT5NotInitializedError("MT5 not initialized. Call initialize() first.")
    
    def get_symbol_info(self, symbol: str) -> Optional[Any]:
        """
        Get symbol information.
        
        Args:
            symbol: Symbol name (e.g., "EURUSD")
            
        Returns:
            Symbol info object or None
            
        Raises:
            MT5SymbolError: If symbol not found
        """
        self.ensure_initialized()
        
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            raise MT5SymbolError(
                f"Symbol not found: {symbol}",
                {'symbol': symbol}
            )
        
        return symbol_info
    
    def enable_symbol(self, symbol: str) -> bool:
        """
        Enable symbol in Market Watch.
        
        Args:
            symbol: Symbol name
            
        Returns:
            True if successful
        """
        self.ensure_initialized()
        
        if not mt5.symbol_select(symbol, True):
            self.logger.warning(f"Failed to enable symbol: {symbol}")
            return False
        
        self.logger.debug(f"Symbol enabled: {symbol}")
        return True
    
    def get_all_symbols(self) -> List[str]:
        """
        Get all available symbols.
        
        Returns:
            List of symbol names
        """
        self.ensure_initialized()
        
        symbols = mt5.symbols_get()
        if symbols is None:
            return []
        
        return [s.name for s in symbols]
    
    def get_account_info(self) -> Optional[Dict[str, Any]]:
        """
        Get account information.
        
        Returns:
            Account info dictionary
        """
        self.ensure_initialized()
        
        account_info = mt5.account_info()
        if account_info is None:
            return None
        
        return {
            'login': account_info.login,
            'balance': account_info.balance,
            'equity': account_info.equity,
            'margin': account_info.margin,
            'margin_free': account_info.margin_free,
            'margin_level': account_info.margin_level,
            'profit': account_info.profit,
            'currency': account_info.currency,
            'leverage': account_info.leverage,
            'server': account_info.server,
        }
    
    def get_terminal_info(self) -> Optional[Dict[str, Any]]:
        """
        Get terminal information.
        
        Returns:
            Terminal info dictionary
        """
        self.ensure_initialized()
        
        terminal_info = mt5.terminal_info()
        if terminal_info is None:
            return None
        
        return {
            'company': terminal_info.company,
            'name': terminal_info.name,
            'path': terminal_info.path,
            'build': terminal_info.build,
            'connected': terminal_info.connected,
            'trade_allowed': terminal_info.trade_allowed,
        }
    
    @staticmethod
    def convert_timeframe(timeframe: Timeframe) -> int:
        """
        Convert our Timeframe enum to MT5 timeframe constant.
        
        Args:
            timeframe: Our timeframe enum
            
        Returns:
            MT5 timeframe constant
            
        Raises:
            MT5TimeframeError: If timeframe not supported
        """
        mt5_timeframe = MT5Connector.TIMEFRAME_MAP.get(timeframe)
        if mt5_timeframe is None:
            raise MT5TimeframeError(
                f"Unsupported timeframe: {timeframe}",
                {'timeframe': timeframe.value}
            )
        return mt5_timeframe
    
    def __enter__(self):
        """Context manager entry"""
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.shutdown()
        return False
