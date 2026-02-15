# Strategy Development Guide

## Creating a Custom Strategy

All strategies inherit from `BaseStrategy`:

```python
from src.strategies.base_strategy import BaseStrategy
from src.core.events import TradeSignalEvent

class MyCustomStrategy(BaseStrategy):
    def __init__(self, name, config):
        super().__init__(name, config)
        self.config = config
        
    def analyze(self, market_data):
        """Analyze market data and return recommendation"""
        # Your analysis logic here
        return {"signal": "BUY", "confidence": 0.85}
    
    def generate_signal(self, context):
        """Generate trading signal based on context"""
        analysis = self.analyze(context.market_data)
        
        if analysis["signal"] == "BUY":
            return TradeSignalEvent(
                strategy_name=self.name,
                symbol=context.symbol,
                action="BUY",
                entry_price=context.current_price,
                confidence=analysis["confidence"],
                risk_per_trade=0.02,
                profit_target=100,
                stop_loss=50
            )
        return None
```

## Strategy Components

### Market Context
Access current market context:

```python
context.symbol          # Trading symbol
context.current_price   # Current ask/bid prices
context.market_data     # OHLCV data
context.indicators      # Calculated indicators
context.volatility      # Current volatility
context.trend           # Current trend direction
context.account         # Account statistics
```

### Technical Indicators

Access 100+ indicators:

```python
from src.indicators.calculator import IndicatorCalculator

calc = IndicatorCalculator()
indicators = {
    'ema20': calc.ema(data['close'], 20),
    'rsi14': calc.rsi(data['close'], 14),
    'atr14': calc.atr(data['high'], data['low'], data['close'], 14),
    'macd': calc.macd(data['close']),
    'bollinger': calc.bollinger_bands(data['close']),
}
```

### Market Structure Analysis

Use ICT market structure:

```python
from src.analysis.structure.market_structure import MarketStructure
from src.analysis.structure.order_blocks import OrderBlockAnalyzer
from src.analysis.structure.fair_value_gaps import FVGDetector

structure = MarketStructure(data)
bos = structure.find_break_of_structure()
choch = structure.find_change_of_character()

ob_analyzer = OrderBlockAnalyzer(data)
order_blocks = ob_analyzer.find_order_blocks()

fvg_detector = FVGDetector(data)
fvgs = fvg_detector.detect_fvgs()
```

## Strategy Configuration

Configure strategy in `config/strategies.yaml`:

```yaml
strategies:
  my_custom_strategy:
    enabled: true
    name: "My Custom Strategy"
    timeframe: 3600  # 1 hour
    parameters:
      threshold: 0.75
      lookback: 50
      min_volume: 1000
```

Access configuration:

```python
def __init__(self, name, config):
    super().__init__(name, config)
    self.threshold = config['parameters']['threshold']
    self.lookback = config['parameters']['lookback']
```

## Entry & Exit Logic

### Entry Signal

```python
def generate_signal(self, context):
    analysis = self.analyze(context.market_data)
    
    if analysis["signal"] == "BUY" and analysis["confidence"] > 0.75:
        return TradeSignalEvent(
            strategy_name=self.name,
            symbol=context.symbol,
            action="BUY",
            entry_price=context.current_price,
            confidence=analysis["confidence"],
            risk_per_trade=0.02,          # 2% account risk
            stop_loss_distance=50,         # 50 pips stop loss
            profit_target_distance=100,    # 100 pips target
            timeframe=self.timeframe
        )
```

### Multiple Profit Targets

```python
return TradeSignalEvent(
    # ... other parameters
    profit_targets=[
        {"level": 1, "distance": 50, "portion": 0.3},   # 30% at 50 pips
        {"level": 2, "distance": 100, "portion": 0.5},  # 50% at 100 pips
        {"level": 3, "distance": 150, "portion": 0.2},  # 20% at 150 pips
    ]
)
```

## Performance Tracking

Monitor strategy performance:

```python
from src.intelligence.performance_tracker import PerformanceTracker

tracker = PerformanceTracker(self.name)
tracker.record_trade(entry_price, exit_price, direction)

stats = tracker.get_statistics()
print(f"Win Rate: {stats.win_rate}")
print(f"Profit Factor: {stats.profit_factor}")
print(f"Avg Trade: {stats.avg_trade_pnl}")
```

## Testing Your Strategy

### Unit Tests

```python
# tests/unit/test_my_strategy.py
import pytest
from src.strategies.my_strategy import MyCustomStrategy

def test_strategy_initialization():
    config = {"parameters": {"threshold": 0.75}}
    strategy = MyCustomStrategy("test", config)
    assert strategy.threshold == 0.75

def test_signal_generation():
    strategy = MyCustomStrategy("test", config)
    context = MockContext()
    signal = strategy.generate_signal(context)
    assert signal is not None
```

### Backtesting

```bash
python scripts/run_backtest.py EURUSD 2024-01-01 2024-12-31 --strategies my_custom_strategy
```

## Best Practices

1. **Input Validation**
   - Check data quality
   - Handle missing values
   - Verify required indicators exist

2. **Risk Management**
   - Always use appropriate stop losses
   - Limit risk per trade
   - Consider account drawdown

3. **Performance Optimization**
   - Cache calculations when possible
   - Avoid redundant computations
   - Use efficient data structures

4. **Signal Quality**
   - Only trade high-confidence signals
   - Verify multiple confirmation indicators
   - Consider market context (volatility, session)

5. **Logging & Monitoring**
   - Log all signals with reasoning
   - Track performance metrics
   - Alert on anomalies

## Example: Complete ICT Strategy

```python
from src.strategies.base_strategy import BaseStrategy
from src.core.events import TradeSignalEvent
from src.analysis.structure.order_blocks import OrderBlockAnalyzer
from src.analysis.structure.fair_value_gaps import FVGDetector

class ICTStrategy(BaseStrategy):
    def __init__(self, name, config):
        super().__init__(name, config)
        self.ob_threshold = config['parameters'].get('ob_threshold', 0.5)
        self.fvg_threshold = config['parameters'].get('fvg_threshold', 0.25)
    
    def generate_signal(self, context):
        data = context.market_data
        
        # Detect order blocks
        ob_analyzer = OrderBlockAnalyzer(data)
        order_blocks = ob_analyzer.find_order_blocks()
        
        # Detect FVGs
        fvg_detector = FVGDetector(data)
        fvgs = fvg_detector.detect_fvgs()
        
        # Check for confluent signals
        if order_blocks and fvgs:
            # Check if price is near OB and FVG
            current_price = context.current_price
            
            for ob in order_blocks[-1:]:  # Last OB
                for fvg in fvgs[-1:]:    # Last FVG
                    if self._are_confluent(ob, fvg, current_price):
                        return TradeSignalEvent(
                            strategy_name=self.name,
                            symbol=context.symbol,
                            action="BUY",
                            entry_price=current_price,
                            confidence=0.85,
                            risk_per_trade=0.02,
                            stop_loss_distance=50,
                            profit_target_distance=150
                        )
        
        return None
    
    def _are_confluent(self, order_block, fvg, current_price):
        # Check if order block and FVG are near current price
        return (order_block.bottom <= current_price <= order_block.top and
                fvg.bottom <= current_price <= fvg.top)
```

## Common Pitfalls

1. **Over-optimization**: Don't over-fit to historical data
2. **Excessive trades**: High win rate with low profit factor is bad
3. **Ignoring costs**: Account for spreads and commissions
4. **No risk management**: Always use stops and position sizing
5. **Curve fitting**: Avoid overly complex conditions
