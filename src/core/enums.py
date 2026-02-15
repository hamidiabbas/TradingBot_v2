"""
Core Enumerations and Constants
All types, enums, and constants used across the trading system.
This centralizes all magic strings and numbers.
"""

from enum import Enum, auto
from typing import Final


# ============================================================================
# SIGNAL ENUMS
# ============================================================================

class SignalType(Enum):
    """Trading signal types"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    CLOSE = "CLOSE"
    

class SignalQuality(Enum):
    """Signal quality classifications"""
    PREMIUM = "PREMIUM"      # 75%+ confidence, multi-strategy agreement
    HIGH = "HIGH"            # 60-75% confidence
    MEDIUM = "MEDIUM"        # 50-60% confidence
    LOW = "LOW"              # 40-50% confidence
    REJECT = "REJECT"        # <40% confidence


class SignalSource(Enum):
    """Signal source types"""
    STRATEGY = "STRATEGY"           # From trading strategy
    MANUAL = "MANUAL"               # Manual entry
    ML_MODEL = "ML_MODEL"           # From ML prediction
    COMBINED = "COMBINED"           # Multi-source consensus
    BACKTEST = "BACKTEST"           # From backtesting


# ============================================================================
# STRATEGY ENUMS
# ============================================================================

class StrategyType(Enum):
    """Trading strategy types"""
    # Technical strategies
    ICT = "ICT"                             # Inner Circle Trader
    SMC = "SMC"                             # Smart Money Concepts
    RTM = "RTM"                             # Real-Time Momentum
    MOMENTUM = "MOMENTUM"                   # Momentum trading
    BREAKOUT = "BREAKOUT"                   # Breakout trading
    MEAN_REVERSION = "MEAN_REVERSION"       # Mean reversion
    SCALPING = "SCALPING"                   # Scalping
    
    # Range/Grid strategies
    GRID = "GRID"                           # Grid trading
    RANGE = "RANGE"                         # Range trading
    
    # Support/Resistance strategies
    PIVOT = "PIVOT"                         # Pivot points
    SUPPORT_RESISTANCE = "SUPPORT_RESISTANCE"  # S/R levels
    
    # Trend strategies
    TREND = "TREND"                         # Trend following
    
    # Volume/News strategies
    VOLUME = "VOLUME"                       # Volume-based
    NEWS = "NEWS"                           # News-based
    
    # Advanced
    INDICATOR_SUITE = "INDICATOR_SUITE"     # Multi-indicator


class StrategyState(Enum):
    """Strategy operational states"""
    ACTIVE = auto()
    PAUSED = auto()
    DISABLED = auto()
    ERROR = auto()


# ============================================================================
# POSITION ENUMS
# ============================================================================

class PositionType(Enum):
    """MT5 position types"""
    BUY = 0
    SELL = 1


class PositionStatus(Enum):
    """Position lifecycle status"""
    PENDING = "PENDING"
    OPENING = "OPENING"
    ACTIVE = "ACTIVE"
    TRAILING = "TRAILING"
    SCALING_IN = "SCALING_IN"
    SCALING_OUT = "SCALING_OUT"
    PARTIAL_CLOSE = "PARTIAL_CLOSE"
    CLOSING = "CLOSING"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"
    ERROR = "ERROR"
    
    # Grid specific
    GRID_ACTIVE = "GRID_ACTIVE"
    
    # Advanced (PATH 2B)
    PARTIAL_PROFIT_ACTIVE = "PARTIAL_PROFIT_ACTIVE"
    BREAKEVEN_PROTECTION = "BREAKEVEN_PROTECTION"
    HEAT_REBALANCING = "HEAT_REBALANCING"
    PYRAMID_SCALING = "PYRAMID_SCALING"
    
    # Entropy-optimized (PATH 2C)
    ENTROPY_OPTIMIZED = "ENTROPY_OPTIMIZED"
    HIGH_INFORMATION = "HIGH_INFORMATION"


class OrderType(Enum):
    """MT5 order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"


class FillingMode(Enum):
    """MT5 order filling modes"""
    FOK = "FOK"        # Fill or Kill
    IOC = "IOC"        # Immediate or Cancel
    RETURN = "RETURN"  # Return (partial fills allowed)


# ============================================================================
# TRADE MANAGEMENT ENUMS
# ============================================================================

class TradeAction(Enum):
    """Trade management actions"""
    HOLD = "HOLD"
    TRAIL_STOP = "TRAIL_STOP"
    PARTIAL_CLOSE = "PARTIAL_CLOSE"
    SCALE_IN = "SCALE_IN"
    EMERGENCY_CLOSE = "EMERGENCY_CLOSE"
    UPDATE_TP = "UPDATE_TP"
    UPDATE_SL = "UPDATE_SL"
    GRID_CLOSE = "GRID_CLOSE"
    REVERSE_SIGNAL = "REVERSE_SIGNAL"
    
    # PATH 2B actions
    PARTIAL_PROFIT_TAKE = "PARTIAL_PROFIT_TAKE"
    FIBONACCI_TRAIL = "FIBONACCI_TRAIL"
    BREAKEVEN_MOVE = "BREAKEVEN_MOVE"
    HEAT_REBALANCE = "HEAT_REBALANCE"
    PROFIT_REINVEST = "PROFIT_REINVEST"
    
    # PATH 2C actions
    ENTROPY_BOOST = "ENTROPY_BOOST"
    LOW_INFORMATION_CLOSE = "LOW_INFORMATION_CLOSE"
    COPULA_OPTIMIZATION = "COPULA_OPTIMIZATION"


class TrailingMethod(Enum):
    """Trailing stop methods"""
    ATR = "ATR"              # ATR-based trailing
    FIBONACCI = "FIBONACCI"  # Fibonacci levels
    FIXED = "FIXED"          # Fixed pips
    PERCENT = "PERCENT"      # Percentage-based
    DYNAMIC = "DYNAMIC"      # Dynamic based on volatility


# ============================================================================
# MARKET ENUMS
# ============================================================================

class Timeframe(Enum):
    """MT5 timeframes"""
    M1 = "M1"       # 1 minute
    M5 = "M5"       # 5 minutes
    M15 = "M15"     # 15 minutes
    M30 = "M30"     # 30 minutes
    H1 = "H1"       # 1 hour
    H4 = "H4"       # 4 hours
    D1 = "D1"       # 1 day
    W1 = "W1"       # 1 week
    MN1 = "MN1"     # 1 month


class MarketRegime(Enum):
    """Market regime classifications"""
    TRENDING_UP = "TRENDING_UP"
    TRENDING_DOWN = "TRENDING_DOWN"
    RANGING = "RANGING"
    VOLATILE = "VOLATILE"
    BREAKOUT = "BREAKOUT"
    REVERSAL = "REVERSAL"
    UNKNOWN = "UNKNOWN"


class SymbolType(Enum):
    """Trading instrument types"""
    FOREX = "FOREX"
    METAL = "METAL"
    INDEX = "INDEX"
    CRYPTO = "CRYPTO"
    COMMODITY = "COMMODITY"


# ============================================================================
# ML ENUMS
# ============================================================================

class ModelType(Enum):
    """ML model types"""
    LSTM = "LSTM"
    RANDOM_FOREST = "RANDOM_FOREST"
    SVM = "SVM"
    ENSEMBLE = "ENSEMBLE"
    BILSTM_ATTENTION = "BILSTM_ATTENTION"
    TRANSFORMER = "TRANSFORMER"


class FeatureSelectionMethod(Enum):
    """Feature selection methods"""
    MUTUAL_INFORMATION = "MUTUAL_INFORMATION"
    COPULA_ENTROPY = "COPULA_ENTROPY"
    TRANSFER_ENTROPY = "TRANSFER_ENTROPY"
    GOLDEN_JACKAL = "GOLDEN_JACKAL"
    GREY_WOLF = "GREY_WOLF"
    COMBINED = "COMBINED"


# ============================================================================
# SYSTEM ENUMS
# ============================================================================

class TradingMode(Enum):
    """Bot operational modes"""
    LIVE = "LIVE"
    PAPER = "PAPER"
    BACKTEST = "BACKTEST"
    SIMULATION = "SIMULATION"


class LogLevel(Enum):
    """Logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class EventType(Enum):
    """System event types"""
    MARKET_DATA = "MARKET_DATA"
    SIGNAL = "SIGNAL"
    ORDER = "ORDER"
    FILL = "FILL"
    POSITION_UPDATE = "POSITION_UPDATE"
    RISK_UPDATE = "RISK_UPDATE"
    ERROR = "ERROR"
    SYSTEM = "SYSTEM"


# ============================================================================
# CONSTANTS
# ============================================================================

# Trading Constants
MAX_POSITIONS: Final = 500
MAX_POSITIONS_PER_SYMBOL: Final = 100
MAX_GRID_POSITIONS_PER_SYMBOL: Final = 200

# Risk Constants
DEFAULT_RISK_PER_TRADE: Final = 0.005  # 0.5%
MAX_PORTFOLIO_RISK: Final = 0.15        # 15%
EMERGENCY_STOP_LOSS: Final = 0.10       # 10%

# Position Sizing Constants
MIN_POSITION_SIZE: Final = 0.01
MAX_POSITION_SIZE: Final = 10.0
DEFAULT_KELLY_MULTIPLIER: Final = 0.3

# Signal Constants
MIN_SIGNAL_CONFIDENCE: Final = 0.40
PREMIUM_SIGNAL_THRESHOLD: Final = 0.75
HIGH_SIGNAL_THRESHOLD: Final = 0.60
MIN_STRATEGY_AGREEMENT: Final = 2

# Timeouts & Delays
ORDER_TIMEOUT_SECONDS: Final = 30
RETRY_DELAY_SECONDS: Final = 3
MAX_RETRIES: Final = 3

# Data Constants
MIN_DATA_POINTS: Final = 100
FEATURE_ENGINEERING_LOOKBACK: Final = 200

# PATH 2C Constants
ENTROPY_BOOST_THRESHOLD: Final = 0.8
LOW_ENTROPY_EXIT_THRESHOLD: Final = 0.4
MAX_SELECTED_FEATURES: Final = 15

# File Extensions
PICKLE_EXT: Final = ".pkl"
JSON_EXT: Final = ".json"
CSV_EXT: Final = ".csv"
YAML_EXT: Final = ".yaml"


# ============================================================================
# TYPE ALIASES
# ============================================================================

# Use these for better type hints
Symbol = str
Price = float
Volume = float
Ticket = int
Confidence = float
