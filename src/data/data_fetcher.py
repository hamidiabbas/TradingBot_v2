"""
Market Data Fetcher
Fetches and processes market data from MT5.
Handles multiple symbols and timeframes efficiently.
"""

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from typing import Optional, Dict, List, Tuple
from datetime import datetime, timedelta

from ..core.enums import Timeframe
from ..core.exceptions import (
    DataException, DataFetchError, DataValidationError,
    InsufficientDataError
)
from ..core.logger import LoggerMixin
from .mt5_connector import MT5Connector


class DataFetcher(LoggerMixin):
    """
    Market data fetcher for MT5.
    Retrieves historical and real-time market data.
    """
    
    def __init__(self, connector: MT5Connector):
        """
        Initialize data fetcher.
        
        Args:
            connector: MT5 connector instance
        """
        super().__init__()
        self.connector = connector
    
    def get_rates(
        self,
        symbol: str,
        timeframe: Timeframe,
        count: int = 500,
        start_pos: int = 0
    ) -> pd.DataFrame:
        """
        Get historical rates for a symbol.
        
        Args:
            symbol: Symbol name (e.g., "EURUSD")
            timeframe: Timeframe enum
            count: Number of bars to retrieve
            start_pos: Starting position (0 = most recent)
            
        Returns:
            DataFrame with OHLCV data and timestamp
            
        Raises:
            DataFetchError: If data cannot be fetched
            InsufficientDataError: If not enough data available
        """
        self.connector.ensure_initialized()
        
        try:
            # Enable symbol
            self.connector.enable_symbol(symbol)
            
            # Convert timeframe
            mt5_timeframe = self.connector.convert_timeframe(timeframe)
            
            # Fetch rates
            rates = mt5.copy_rates_from_pos(symbol, mt5_timeframe, start_pos, count)
            
            if rates is None or len(rates) == 0:
                error = mt5.last_error()
                raise DataFetchError(
                    f"Failed to fetch rates for {symbol}",
                    {
                        'symbol': symbol,
                        'timeframe': timeframe.value,
                        'error_code': error[0],
                        'error_msg': error[1]
                    }
                )
            
            # Convert to DataFrame
            df = pd.DataFrame(rates)
            
            # Convert time to datetime
            df['time'] = pd.to_datetime(df['time'], unit='s')
            
            # Rename columns for clarity
            df.rename(columns={
                'time': 'timestamp',
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'tick_volume': 'volume',
                'spread': 'spread',
                'real_volume': 'real_volume'
            }, inplace=True)
            
            # Set timestamp as index
            df.set_index('timestamp', inplace=True)
            
            # Validate data
            self._validate_dataframe(df, symbol, timeframe, count)
            
            self.logger.debug(
                f"Fetched {len(df)} bars for {symbol} {timeframe.value}"
            )
            
            return df
            
        except DataException:
            raise
        except Exception as e:
            raise DataFetchError(
                f"Error fetching data: {e}",
                {'symbol': symbol, 'timeframe': timeframe.value}
            )
    
    def get_rates_range(
        self,
        symbol: str,
        timeframe: Timeframe,
        date_from: datetime,
        date_to: datetime
    ) -> pd.DataFrame:
        """
        Get historical rates for a date range.
        
        Args:
            symbol: Symbol name
            timeframe: Timeframe enum
            date_from: Start date
            date_to: End date
            
        Returns:
            DataFrame with OHLCV data
            
        Raises:
            DataFetchError: If data cannot be fetched
        """
        self.connector.ensure_initialized()
        
        try:
            # Enable symbol
            self.connector.enable_symbol(symbol)
            
            # Convert timeframe
            mt5_timeframe = self.connector.convert_timeframe(timeframe)
            
            # Fetch rates
            rates = mt5.copy_rates_range(
                symbol,
                mt5_timeframe,
                date_from,
                date_to
            )
            
            if rates is None or len(rates) == 0:
                error = mt5.last_error()
                raise DataFetchError(
                    f"Failed to fetch rates for {symbol}",
                    {
                        'symbol': symbol,
                        'timeframe': timeframe.value,
                        'date_from': date_from,
                        'date_to': date_to,
                        'error_code': error[0],
                        'error_msg': error[1]
                    }
                )
            
            # Convert to DataFrame
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            
            df.rename(columns={
                'time': 'timestamp',
                'tick_volume': 'volume'
            }, inplace=True)
            
            df.set_index('timestamp', inplace=True)
            
            self.logger.debug(
                f"Fetched {len(df)} bars for {symbol} {timeframe.value} "
                f"from {date_from} to {date_to}"
            )
            
            return df
            
        except DataException:
            raise
        except Exception as e:
            raise DataFetchError(
                f"Error fetching date range: {e}",
                {'symbol': symbol, 'timeframe': timeframe.value}
            )
    
    def get_current_price(self, symbol: str) -> Dict[str, float]:
        """
        Get current price for a symbol.
        
        Args:
            symbol: Symbol name
            
        Returns:
            Dictionary with bid, ask, last prices
            
        Raises:
            DataFetchError: If price cannot be fetched
        """
        self.connector.ensure_initialized()
        
        try:
            # Enable symbol
            self.connector.enable_symbol(symbol)
            
            # Get tick
            tick = mt5.symbol_info_tick(symbol)
            
            if tick is None:
                error = mt5.last_error()
                raise DataFetchError(
                    f"Failed to get price for {symbol}",
                    {
                        'symbol': symbol,
                        'error_code': error[0],
                        'error_msg': error[1]
                    }
                )
            
            return {
                'bid': tick.bid,
                'ask': tick.ask,
                'last': tick.last,
                'time': datetime.fromtimestamp(tick.time)
            }
            
        except DataException:
            raise
        except Exception as e:
            raise DataFetchError(
                f"Error fetching current price: {e}",
                {'symbol': symbol}
            )
    
    def get_multi_timeframe_data(
        self,
        symbol: str,
        timeframes: List[Timeframe],
        count: int = 500
    ) -> Dict[Timeframe, pd.DataFrame]:
        """
        Get data for multiple timeframes at once.
        
        Args:
            symbol: Symbol name
            timeframes: List of timeframes
            count: Number of bars per timeframe
            
        Returns:
            Dictionary mapping timeframe to DataFrame
        """
        result = {}
        
        for timeframe in timeframes:
            try:
                df = self.get_rates(symbol, timeframe, count)
                result[timeframe] = df
            except DataException as e:
                self.logger.error(
                    f"Failed to fetch {symbol} {timeframe.value}: {e}"
                )
                continue
        
        if not result:
            raise DataFetchError(
                f"Failed to fetch any timeframe data for {symbol}",
                {'symbol': symbol, 'timeframes': [tf.value for tf in timeframes]}
            )
        
        return result
    
    def get_multi_symbol_data(
        self,
        symbols: List[str],
        timeframe: Timeframe,
        count: int = 500
    ) -> Dict[str, pd.DataFrame]:
        """
        Get data for multiple symbols at once.
        
        Args:
            symbols: List of symbol names
            timeframe: Timeframe enum
            count: Number of bars
            
        Returns:
            Dictionary mapping symbol to DataFrame
        """
        result = {}
        
        for symbol in symbols:
            try:
                df = self.get_rates(symbol, timeframe, count)
                result[symbol] = df
            except DataException as e:
                self.logger.error(
                    f"Failed to fetch {symbol}: {e}"
                )
                continue
        
        if not result:
            raise DataFetchError(
                f"Failed to fetch any symbol data",
                {'symbols': symbols, 'timeframe': timeframe.value}
            )
        
        return result
    
    def _validate_dataframe(
        self,
        df: pd.DataFrame,
        symbol: str,
        timeframe: Timeframe,
        min_bars: int
    ) -> None:
        """
        Validate fetched data.
        
        Args:
            df: DataFrame to validate
            symbol: Symbol name
            timeframe: Timeframe
            min_bars: Minimum required bars
            
        Raises:
            InsufficientDataError: If data is insufficient
            DataValidationError: If data is invalid
        """
        # Check if enough data
        if len(df) < min_bars:
            raise InsufficientDataError(
                f"Insufficient data for {symbol} {timeframe.value}",
                {
                    'symbol': symbol,
                    'timeframe': timeframe.value,
                    'expected': min_bars,
                    'received': len(df)
                }
            )
        
        # Check for required columns
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            raise DataValidationError(
                f"Missing columns in data",
                {'symbol': symbol, 'missing': missing_cols}
            )
        
        # Check for NaN values
        if df[required_cols].isnull().any().any():
            raise DataValidationError(
                f"NaN values found in data",
                {'symbol': symbol, 'timeframe': timeframe.value}
            )
        
        # Check for invalid OHLC relationships
        invalid_ohlc = (
            (df['high'] < df['low']) |
            (df['high'] < df['open']) |
            (df['high'] < df['close']) |
            (df['low'] > df['open']) |
            (df['low'] > df['close'])
        )
        
        if invalid_ohlc.any():
            raise DataValidationError(
                f"Invalid OHLC relationships in data",
                {
                    'symbol': symbol,
                    'timeframe': timeframe.value,
                    'invalid_count': invalid_ohlc.sum()
                }
            )
    
    def resample_timeframe(
        self,
        df: pd.DataFrame,
        target_timeframe: str
    ) -> pd.DataFrame:
        """
        Resample data to a different timeframe.
        
        Args:
            df: Source DataFrame with OHLCV data
            target_timeframe: Target timeframe (e.g., '1H', '4H', '1D')
            
        Returns:
            Resampled DataFrame
        """
        resampled = df.resample(target_timeframe).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()
        
        return resampled
    
    def get_symbol_point(self, symbol: str) -> float:
        """
        Get point size for a symbol.
        
        Args:
            symbol: Symbol name
            
        Returns:
            Point size (minimum price change)
        """
        symbol_info = self.connector.get_symbol_info(symbol)
        return symbol_info.point
    
    def get_symbol_digits(self, symbol: str) -> int:
        """
        Get number of decimal places for a symbol.
        
        Args:
            symbol: Symbol name
            
        Returns:
            Number of digits
        """
        symbol_info = self.connector.get_symbol_info(symbol)
        return symbol_info.digits
