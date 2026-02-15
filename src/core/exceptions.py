"""
Custom Exception Classes
All custom exceptions for the trading bot system.
Provides detailed error information for debugging and logging.
"""

from typing import Optional, Any, Dict


class TradingBotException(Exception):
    """
    Base exception for all trading bot errors.
    All custom exceptions inherit from this.
    """
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self) -> str:
        if self.details:
            details_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
            return f"{self.message} ({details_str})"
        return self.message


# ============================================================================
# DATA EXCEPTIONS
# ============================================================================

class DataException(TradingBotException):
    """Base class for data-related errors"""
    pass


class DataFetchError(DataException):
    """Failed to fetch market data"""
    pass


class DataValidationError(DataException):
    """Data validation failed"""
    pass


class InsufficientDataError(DataException):
    """Not enough data points for analysis"""
    pass


class DataCacheError(DataException):
    """Error accessing data cache"""
    pass


# ============================================================================
# MT5 EXCEPTIONS
# ============================================================================

class MT5Exception(TradingBotException):
    """Base class for MetaTrader 5 errors"""
    pass


class MT5ConnectionError(MT5Exception):
    """Failed to connect to MT5"""
    pass


class MT5NotInitializedError(MT5Exception):
    """MT5 not initialized"""
    pass


class MT5SymbolError(MT5Exception):
    """Symbol not found or not available"""
    pass


class MT5TimeframeError(MT5Exception):
    """Invalid timeframe"""
    pass


# ============================================================================
# STRATEGY EXCEPTIONS
# ============================================================================

class StrategyException(TradingBotException):
    """Base class for strategy-related errors"""
    pass


class StrategyInitializationError(StrategyException):
    """Strategy failed to initialize"""
    pass


class StrategyExecutionError(StrategyException):
    """Strategy execution failed"""
    pass


class InvalidStrategyStateError(StrategyException):
    """Strategy in invalid state for operation"""
    pass


class StrategyConfigError(StrategyException):
    """Invalid strategy configuration"""
    pass


# ============================================================================
# SIGNAL EXCEPTIONS
# ============================================================================

class SignalException(TradingBotException):
    """Base class for signal-related errors"""
    pass


class InvalidSignalError(SignalException):
    """Signal validation failed"""
    pass


class SignalConflictError(SignalException):
    """Conflicting signals detected"""
    pass


class SignalQualityError(SignalException):
    """Signal quality below threshold"""
    pass


# ============================================================================
# EXECUTION EXCEPTIONS
# ============================================================================

class ExecutionException(TradingBotException):
    """Base class for trade execution errors"""
    pass


class OrderExecutionError(ExecutionException):
    """Failed to execute order"""
    pass


class OrderValidationError(ExecutionException):
    """Order validation failed"""
    pass


class OrderTimeoutError(ExecutionException):
    """Order execution timed out"""
    pass


class InsufficientMarginError(ExecutionException):
    """Insufficient margin for trade"""
    pass


class InvalidOrderTypeError(ExecutionException):
    """Invalid order type"""
    pass


class FillingModeError(ExecutionException):
    """Invalid or unsupported filling mode"""
    pass


# ============================================================================
# POSITION EXCEPTIONS
# ============================================================================

class PositionException(TradingBotException):
    """Base class for position management errors"""
    pass


class PositionNotFoundError(PositionException):
    """Position not found"""
    pass


class PositionLimitError(PositionException):
    """Position limit exceeded"""
    pass


class InvalidPositionStateError(PositionException):
    """Position in invalid state"""
    pass


class PositionModificationError(PositionException):
    """Failed to modify position"""
    pass


class PositionCloseError(PositionException):
    """Failed to close position"""
    pass


# ============================================================================
# RISK EXCEPTIONS
# ============================================================================

class RiskException(TradingBotException):
    """Base class for risk management errors"""
    pass


class RiskLimitExceededError(RiskException):
    """Risk limit exceeded"""
    pass


class PortfolioHeatError(RiskException):
    """Portfolio heat threshold exceeded"""
    pass


class InvalidRiskParametersError(RiskException):
    """Invalid risk parameters"""
    pass


class DrawdownLimitError(RiskException):
    """Drawdown limit exceeded"""
    pass


class CorrelationError(RiskException):
    """Correlation calculation error"""
    pass


# ============================================================================
# ML EXCEPTIONS
# ============================================================================

class MLException(TradingBotException):
    """Base class for ML-related errors"""
    pass


class ModelNotFoundError(MLException):
    """ML model not found"""
    pass


class ModelLoadError(MLException):
    """Failed to load ML model"""
    pass


class ModelPredictionError(MLException):
    """Model prediction failed"""
    pass


class FeatureEngineeringError(MLException):
    """Feature engineering failed"""
    pass


class ModelTrainingError(MLException):
    """Model training failed"""
    pass


# ============================================================================
# CONFIGURATION EXCEPTIONS
# ============================================================================

class ConfigException(TradingBotException):
    """Base class for configuration errors"""
    pass


class ConfigLoadError(ConfigException):
    """Failed to load configuration"""
    pass


class ConfigValidationError(ConfigException):
    """Configuration validation failed"""
    pass


class MissingConfigError(ConfigException):
    """Required configuration missing"""
    pass


class InvalidConfigValueError(ConfigException):
    """Invalid configuration value"""
    pass


# ============================================================================
# SYSTEM EXCEPTIONS
# ============================================================================

class SystemException(TradingBotException):
    """Base class for system-level errors"""
    pass


class InitializationError(SystemException):
    """System initialization failed"""
    pass


class ShutdownError(SystemException):
    """System shutdown error"""
    pass


class StateError(SystemException):
    """Invalid system state"""
    pass


class ResourceError(SystemException):
    """Resource allocation or access error"""
    pass


# ============================================================================
# BACKTESTING EXCEPTIONS
# ============================================================================

class BacktestException(TradingBotException):
    """Base class for backtesting errors"""
    pass


class BacktestDataError(BacktestException):
    """Backtesting data error"""
    pass


class BacktestExecutionError(BacktestException):
    """Backtest execution error"""
    pass


class InvalidBacktestPeriodError(BacktestException):
    """Invalid backtesting period"""
    pass
