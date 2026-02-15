"""
Configuration Management
Centralized configuration for the trading bot.
Loads settings from YAML files and environment variables.
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from .enums import (
    TradingMode, Timeframe, StrategyType, 
    DEFAULT_RISK_PER_TRADE, MAX_POSITIONS,
    PREMIUM_SIGNAL_THRESHOLD
)
from .exceptions import ConfigException, ConfigLoadError, ConfigValidationError
from .logger import get_logger


logger = get_logger(__name__)


@dataclass
class MT5Config:
    """MetaTrader 5 connection configuration"""
    login: int = 0
    password: str = ""
    server: str = ""
    timeout: int = 60000
    portable: bool = False


@dataclass
class SymbolConfig:
    """Trading symbol configuration"""
    symbol: str
    enabled: bool = True
    max_positions: int = 10
    timeframes: List[Timeframe] = field(default_factory=lambda: [Timeframe.H1])


@dataclass
class StrategyConfig:
    """Strategy-specific configuration"""
    strategy_type: StrategyType
    enabled: bool = True
    symbols: List[str] = field(default_factory=list)
    timeframes: List[Timeframe] = field(default_factory=lambda: [Timeframe.H1])
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RiskConfig:
    """Risk management configuration"""
    max_portfolio_risk: float = 0.15
    max_risk_per_trade: float = DEFAULT_RISK_PER_TRADE
    max_positions: int = MAX_POSITIONS
    max_positions_per_symbol: int = 100
    max_drawdown: float = 0.10
    kelly_multiplier: float = 0.3
    use_correlation_adjustment: bool = True


@dataclass
class SignalConfig:
    """Signal generation configuration"""
    min_confidence: float = 0.40
    premium_threshold: float = PREMIUM_SIGNAL_THRESHOLD
    high_threshold: float = 0.60
    min_strategy_agreement: int = 2
    enable_ml_filtering: bool = False


@dataclass
class ExecutionConfig:
    """Trade execution configuration"""
    max_slippage_pips: float = 2.0
    order_timeout: int = 30
    max_retries: int = 3
    retry_delay: int = 3
    use_dynamic_filling: bool = True


@dataclass
class TradingBotConfig:
    """Main trading bot configuration"""
    # System
    trading_mode: TradingMode = TradingMode.PAPER
    enable_trading: bool = False
    
    # Components
    mt5: MT5Config = field(default_factory=MT5Config)
    symbols: List[SymbolConfig] = field(default_factory=list)
    strategies: List[StrategyConfig] = field(default_factory=list)
    risk: RiskConfig = field(default_factory=RiskConfig)
    signal: SignalConfig = field(default_factory=SignalConfig)
    execution: ExecutionConfig = field(default_factory=ExecutionConfig)
    
    # Paths
    log_dir: str = "logs"
    data_dir: str = "data"
    results_dir: str = "results"
    model_dir: str = "models"


class ConfigManager:
    """
    Configuration manager that loads and validates settings.
    Supports YAML files and environment variable overrides.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Path to main config file (default: config/config.yaml)
        """
        self.config_path = config_path or Path("config/config.yaml")
        self.config: Optional[TradingBotConfig] = None
        self.logger = get_logger(self.__class__.__name__)
    
    def load(self) -> TradingBotConfig:
        """
        Load configuration from file and environment variables.
        
        Returns:
            Loaded configuration
            
        Raises:
            ConfigLoadError: If config file cannot be loaded
            ConfigValidationError: If config validation fails
        """
        try:
            # Load YAML config
            if self.config_path.exists():
                self.logger.info(f"Loading config from {self.config_path}")
                config_dict = self._load_yaml(self.config_path)
            else:
                self.logger.warning(f"Config file not found: {self.config_path}, using defaults")
                config_dict = {}
            
            # Apply environment variable overrides
            config_dict = self._apply_env_overrides(config_dict)
            
            # Build config object
            self.config = self._build_config(config_dict)
            
            # Validate
            self._validate_config(self.config)
            
            self.logger.info("Configuration loaded successfully")
            return self.config
            
        except Exception as e:
            raise ConfigLoadError(f"Failed to load config: {e}", {'path': str(self.config_path)})
    
    def _load_yaml(self, path: Path) -> Dict[str, Any]:
        """Load YAML file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            raise ConfigLoadError(f"Invalid YAML: {e}")
        except Exception as e:
            raise ConfigLoadError(f"Cannot read file: {e}")
    
    def _apply_env_overrides(self, config_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides"""
        # MT5 credentials from environment
        if 'mt5' not in config_dict:
            config_dict['mt5'] = {}
        
        mt5_login = os.getenv('MT5_LOGIN')
        mt5_password = os.getenv('MT5_PASSWORD')
        mt5_server = os.getenv('MT5_SERVER')
        
        if mt5_login:
            config_dict['mt5']['login'] = int(mt5_login)
        if mt5_password:
            config_dict['mt5']['password'] = mt5_password
        if mt5_server:
            config_dict['mt5']['server'] = mt5_server
        
        # Trading mode override
        trading_mode = os.getenv('TRADING_MODE')
        if trading_mode:
            config_dict['trading_mode'] = trading_mode
        
        return config_dict
    
    def _build_config(self, config_dict: Dict[str, Any]) -> TradingBotConfig:
        """Build config object from dictionary"""
        # Build MT5 config
        mt5_dict = config_dict.get('mt5', {})
        mt5_config = MT5Config(**mt5_dict)
        
        # Build symbol configs
        symbols = []
        for symbol_dict in config_dict.get('symbols', []):
            # Convert timeframe strings to enum
            if 'timeframes' in symbol_dict:
                symbol_dict['timeframes'] = [
                    Timeframe(tf) for tf in symbol_dict['timeframes']
                ]
            symbols.append(SymbolConfig(**symbol_dict))
        
        # Build strategy configs
        strategies = []
        for strategy_dict in config_dict.get('strategies', []):
            # Convert strategy type string to enum
            if 'strategy_type' in strategy_dict:
                strategy_dict['strategy_type'] = StrategyType(strategy_dict['strategy_type'])
            # Convert timeframes
            if 'timeframes' in strategy_dict:
                strategy_dict['timeframes'] = [
                    Timeframe(tf) for tf in strategy_dict['timeframes']
                ]
            strategies.append(StrategyConfig(**strategy_dict))
        
        # Build risk config
        risk_dict = config_dict.get('risk', {})
        risk_config = RiskConfig(**risk_dict)
        
        # Build signal config
        signal_dict = config_dict.get('signal', {})
        signal_config = SignalConfig(**signal_dict)
        
        # Build execution config
        execution_dict = config_dict.get('execution', {})
        execution_config = ExecutionConfig(**execution_dict)
        
        # Build main config
        trading_mode_str = config_dict.get('trading_mode', 'PAPER')
        trading_mode = TradingMode(trading_mode_str)
        
        return TradingBotConfig(
            trading_mode=trading_mode,
            enable_trading=config_dict.get('enable_trading', False),
            mt5=mt5_config,
            symbols=symbols,
            strategies=strategies,
            risk=risk_config,
            signal=signal_config,
            execution=execution_config,
            log_dir=config_dict.get('log_dir', 'logs'),
            data_dir=config_dict.get('data_dir', 'data'),
            results_dir=config_dict.get('results_dir', 'results'),
            model_dir=config_dict.get('model_dir', 'models')
        )
    
    def _validate_config(self, config: TradingBotConfig) -> None:
        """Validate configuration"""
        errors = []
        
        # Validate MT5 credentials for live mode
        if config.trading_mode == TradingMode.LIVE:
            if not config.mt5.login or not config.mt5.password:
                errors.append("MT5 credentials required for LIVE mode")
        
        # Validate risk parameters
        if config.risk.max_risk_per_trade <= 0 or config.risk.max_risk_per_trade > 0.1:
            errors.append("max_risk_per_trade must be between 0 and 0.1 (10%)")
        
        if config.risk.max_portfolio_risk <= 0 or config.risk.max_portfolio_risk > 1.0:
            errors.append("max_portfolio_risk must be between 0 and 1.0 (100%)")
        
        # Validate signal thresholds
        if not (0 <= config.signal.min_confidence <= 1.0):
            errors.append("min_confidence must be between 0 and 1")
        
        # Validate symbols
        if not config.symbols and config.enable_trading:
            errors.append("No symbols configured")
        
        # Validate strategies
        if not config.strategies and config.enable_trading:
            errors.append("No strategies configured")
        
        if errors:
            raise ConfigValidationError(
                "Configuration validation failed",
                {'errors': errors}
            )
    
    def save(self, path: Optional[Path] = None) -> None:
        """
        Save current configuration to YAML file.
        
        Args:
            path: Output path (default: original config path)
        """
        if not self.config:
            raise ConfigException("No configuration loaded")
        
        output_path = path or self.config_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert config to dictionary
        config_dict = self._config_to_dict(self.config)
        
        # Write YAML
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)
        
        self.logger.info(f"Configuration saved to {output_path}")
    
    def _config_to_dict(self, config: TradingBotConfig) -> Dict[str, Any]:
        """Convert config object to dictionary for YAML export"""
        return {
            'trading_mode': config.trading_mode.value,
            'enable_trading': config.enable_trading,
            'mt5': {
                'login': config.mt5.login,
                'password': '***',  # Don't save password
                'server': config.mt5.server,
                'timeout': config.mt5.timeout
            },
            'symbols': [
                {
                    'symbol': s.symbol,
                    'enabled': s.enabled,
                    'max_positions': s.max_positions,
                    'timeframes': [tf.value for tf in s.timeframes]
                }
                for s in config.symbols
            ],
            'strategies': [
                {
                    'strategy_type': s.strategy_type.value,
                    'enabled': s.enabled,
                    'symbols': s.symbols,
                    'timeframes': [tf.value for tf in s.timeframes],
                    'parameters': s.parameters
                }
                for s in config.strategies
            ],
            'risk': {
                'max_portfolio_risk': config.risk.max_portfolio_risk,
                'max_risk_per_trade': config.risk.max_risk_per_trade,
                'max_positions': config.risk.max_positions,
                'max_drawdown': config.risk.max_drawdown,
                'kelly_multiplier': config.risk.kelly_multiplier
            },
            'signal': {
                'min_confidence': config.signal.min_confidence,
                'premium_threshold': config.signal.premium_threshold,
                'min_strategy_agreement': config.signal.min_strategy_agreement
            },
            'execution': {
                'max_slippage_pips': config.execution.max_slippage_pips,
                'order_timeout': config.execution.order_timeout,
                'max_retries': config.execution.max_retries
            }
        }


# Global config instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> TradingBotConfig:
    """
    Get the global configuration instance.
    Loads config on first call.
    
    Returns:
        Global configuration
    """
    global _config_manager
    
    if _config_manager is None:
        _config_manager = ConfigManager()
        _config_manager.load()
    
    if _config_manager.config is None:
        raise ConfigException("Configuration not loaded")
    
    return _config_manager.config
