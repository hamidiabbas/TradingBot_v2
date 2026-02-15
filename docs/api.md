# API Reference

## Event Bus

### Publishing Events

```python
from src.core.event_bus import EventBus
from src.core.events import TradeSignalEvent

bus = EventBus()
signal = TradeSignalEvent(symbol="EURUSD", action="BUY", confidence=0.85)
bus.publish(signal)
```

### Subscribing to Events

```python
def on_signal(event):
    print(f"Signal: {event.action} {event.symbol}")

bus.subscribe(TradeSignalEvent, on_signal)
```

## Strategy Interface

### Creating a Custom Strategy

```python
from src.strategies.base_strategy import BaseStrategy

class MyStrategy(BaseStrategy):
    def __init__(self, name, config):
        super().__init__(name, config)
    
    def analyze(self, data):
        # Perform analysis
        return signal
    
    def generate_signal(self, context):
        # Generate trading signal
        return TradeSignal(...)
```

## Risk Management API

### Position Sizing

```python
from src.risk.position_sizer import PositionSizer

sizer = PositionSizer(method="kelly", kelly_fraction=0.25)
position_size = sizer.calculate(
    account_balance=10000,
    risk_per_trade=0.02,
    stop_loss_pips=50
)
```

### Risk Orchestrator

```python
from src.risk.orchestrator import RiskOrchestrator

orchestrator = RiskOrchestrator(config)

# Check if trade is acceptable
trade_allowed = orchestrator.check_pre_entry(symbol, direction)
```

## Data Pipeline

### Accessing Features

```python
from src.data.feature_extractor import FeatureExtractor

extractor = FeatureExtractor(config)
features = extractor.extract(ohlcv_data)
# Returns dict with 100+ features
```

### Warmup Manager

```python
from src.data.warmup_manager import WarmupManager

warmup = WarmupManager(indicator_lookback=200)
is_ready = warmup.check_readiness(current_bars)
```

## Indicators

### Using Indicators

```python
from src.indicators.calculator import IndicatorCalculator

calc = IndicatorCalculator()

# Trend indicators
ema = calc.ema(close_prices, period=20)
sma = calc.sma(close_prices, period=50)

# Momentum indicators
rsi = calc.rsi(close_prices, period=14)
macd = calc.macd(close_prices)

# Volatility indicators
atr = calc.atr(high, low, close, period=14)
bb = calc.bollinger_bands(close_prices, period=20, std_dev=2)

# Volume indicators
obv = calc.obv(close_prices, volumes)
mfi = calc.mfi(high, low, close, volume, period=14)
```

## Market Analysis

### ICT Market Structure

```python
from src.analysis.structure.market_structure import MarketStructure
from src.analysis.structure.order_blocks import OrderBlockAnalyzer

structure = MarketStructure(data)
bos_points = structure.find_break_of_structure()
choch_points = structure.find_change_of_character()

ob_analyzer = OrderBlockAnalyzer(data)
order_blocks = ob_analyzer.find_order_blocks()
```

### Fair Value Gaps

```python
from src.analysis.structure.fair_value_gaps import FVGDetector

detector = FVGDetector(data)
fvgs = detector.detect_fvgs()
# Returns list of FVG objects with price ranges
```

## Execution API

### Smart Order Router

```python
from src.execution.smart_router import SmartOrderRouter

router = SmartOrderRouter(config, mt5_client)

order = router.route_order(
    symbol="EURUSD",
    direction="BUY",
    size=0.1,
    entry_price=1.0850,
    stop_loss=1.0800,
    take_profits=[1.0900, 1.0950, 1.1000]
)
```

### Order Manager

```python
from src.execution.order_manager import OrderManager

mgr = OrderManager(mt5_client)

# Get order status
orders = mgr.get_open_orders()

# Modify order
mgr.modify_order(order_id, new_stop_loss=1.0750)

# Close order
mgr.close_order(order_id)
```

## Monitoring

### Real-Time Metrics

```python
from src.monitoring.metrics import MetricsCollector

collector = MetricsCollector()

# Get current metrics
metrics = collector.get_metrics()
print(metrics.win_rate)
print(metrics.sharpe_ratio)
print(metrics.max_drawdown)
```

### Strategy Monitor

```python
from src.monitoring.strategy_monitor import StrategyMonitor

monitor = StrategyMonitor(config)

# Get per-strategy stats
stats = monitor.get_strategy_stats("ict_strategy")
print(stats.trades)
print(stats.profit_factor)
```

## Database

### Queries

```python
from src.database.queries import TradeQueries

queries = TradeQueries(session)

# Get recent trades
recent = queries.get_recent_trades(symbol, limit=100)

# Get trades by date
trades = queries.get_trades_by_date(
    symbol="EURUSD",
    start_date="2026-01-01",
    end_date="2026-02-01"
)

# Get statistics
stats = queries.get_trade_statistics(symbol)
```

### Models

```python
from src.database.models import Trade, Position

# Create trade record
trade = Trade(
    symbol="EURUSD",
    direction="BUY",
    entry_price=1.0850,
    size=0.1,
    timestamp=datetime.now()
)
session.add(trade)
session.commit()
```

## Backtesting

### Running Backtest

```python
from src.backtest.engine import BacktestEngine

engine = BacktestEngine(config)

result = engine.run(
    symbol="EURUSD",
    start_date="2024-01-01",
    end_date="2024-12-31",
    strategies=["ict_strategy", "momentum_strategy"],
    initial_capital=10000
)

print(result.total_return)
print(result.sharpe_ratio)
print(result.max_drawdown)
```

## Configuration API

### Loading Configuration

```python
from src.core.config import Config

config = Config()
config.load_from_file("config/config.yaml")

# Access settings
capital = config.trading.initial_capital
symbols = config.trading.symbols
```

### Updating Configuration

```python
config.update({
    "risk_management.max_daily_loss": 0.03,
    "strategies.weights.ict_strategy": 0.5
})

config.save()
```
