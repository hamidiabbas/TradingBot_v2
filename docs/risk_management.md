# Risk Management Guide

## 4-Level Risk Framework

TradingBot_v2 implements a hierarchical 4-level risk management system:

## Level 0: Pre-Entry Filter

Prevents trading during high-risk events before entry.

### News Filter
```yaml
level_0_pre_entry:
  news_filter:
    high_impact_events_only: true
    exclude_major_news: 1800  # seconds before/after
```

**Configuration:**
- Automatically skip high-impact news events
- Define exclusion window (e.g., 30 minutes before)
- Track economic calendar updates

**Implementation:**
```python
from src.risk.level_0_filter import PreEntryFilter

filter = PreEntryFilter(config)
can_enter = filter.check_news_filter(symbol)
# Returns False if major news within exclusion window
```

### Sentiment Filter
```yaml
level_0_pre_entry:
  sentiment_filter:
    min_sentiment_score: 0.3  # -1.0 to 1.0
```

**Configuration:**
- Minimum sentiment score required
- Alert on extreme sentiment
- Track sentiment trends

## Level 1: Pre-Trade Validation

Validates each individual trade before execution.

### Correlation Check
```yaml
level_1_pre_trade:
  correlation_check:
    max_correlation: 0.7
    check_major_pairs: true
```

**Configuration:**
- Maximum correlation with existing positions
- Check against major pairs only
- Dynamic correlation calculation

**Implementation:**
```python
from src.risk.level_1_validator import PreTradeValidator

validator = PreTradeValidator(config)
is_valid = validator.validate_trade(
    symbol="EURUSD",
    direction="BUY",
    size=0.1
)
# Checks correlation with open positions
```

### Margin Check
```yaml
level_1_pre_trade:
  margin_check:
    min_margin_ratio: 2.0
```

**Configuration:**
- Minimum free margin ratio
- Prevents over-leverage
- Account for worst-case slippage

## Level 2: Portfolio-Level Risk

Manages aggregate portfolio risk.

### Position Limits
```yaml
level_2_portfolio:
  max_positions: 5
  max_correlation_per_pair: 0.8
  max_sector_concentration: 0.3
```

**Configuration:**
- Maximum concurrent positions
- Correlation limits per token
- Sector concentration limits

### Dynamic Adjustments
```python
from src.risk.level_2_portfolio import PortfolioRiskManager

manager = PortfolioRiskManager(config)
allowed_size = manager.adjust_position_size(
    requested_size=1000,
    symbol="EURUSD"
)
# Reduces size if portfolio limits approaching
```

## Level 3: In-Trade Monitoring

Continuous monitoring and adjustment during trades.

### Drawdown Monitoring
```yaml
level_3_monitor:
  continuous_monitoring: true
  check_interval: 60  # seconds
  breach_actions:
    - partial_close      # Close 50% of position
    - reduce_size        # Reduce future sizes
    - alert              # Send alert
```

**Configuration:**
- Check frequency (every 60 seconds)
- Breach actions (auto close, reduce, alert)
- Stop loss adjustments

### In-Trade Stops
```python
from src.risk.level_3_monitor import InTradeMonitor

monitor = InTradeMonitor(config)
should_close = monitor.check_in_trade_stops(
    position_id=12345,
    current_price=1.0850
)
# Returns True if stop triggered
```

## Position Sizing

### Kelly Criterion
```yaml
position_sizing:
  method: "kelly"
  kelly_fraction: 0.25  # Use 25% of Kelly
```

**Calculation:**
```
Position Size = (Win Rate × Avg Win - Loss Rate × Avg Loss) / Avg Win
Kelly Fraction = Recommended Size × 0.25
```

**Safe Position Size:**
```python
from src.risk.position_sizer import PositionSizer

sizer = PositionSizer(method="kelly", kelly_fraction=0.25)
size = sizer.calculate(
    account_balance=10000,
    risk_per_trade=0.02,     # 2% per trade
    stop_loss_pips=50,
    win_rate=0.55,
    avg_win=100,
    avg_loss=50
)
```

### Fixed Percentage
```yaml
position_sizing:
  method: "fixed_percent"
  fixed_percent: 0.02  # 2% per trade
```

Simple and consistent:
```python
size = sizer.calculate(
    account_balance=10000,
    risk_per_trade=0.02
)
```

### ATR-Based
```yaml
position_sizing:
  method: "atr_based"
```

Adjusts for volatility:
```python
size = sizer.calculate(
    account_balance=10000,
    risk_per_trade=0.02,
    atr=0.0050,           # Average True Range
    entry_price=1.0850
)
```

## Exit Management

### Trailing Stops
```yaml
exit_management:
  trailing_stop:
    enabled: true
    initial_distance: 50  # pips
    trailing_step: 10     # pips
```

**Behavior:**
- Starts 50 pips from entry
- Moves up 10 pips per new high
- Never moves down
- Limits loss to initial distance

### Partial Exits
```yaml
exit_management:
  partial_exits:
    enabled: true
    levels:
      - ratio: 0.5          # Close 50% at first TP
        tp_distance: 100    # 100 pips profit
      - ratio: 0.3          # Close 30% at second TP
        tp_distance: 150
      - ratio: 0.2          # Close 20% at third TP
        tp_distance: 200
```

**Benefits:**
- Lock in profits early
- Let winners run
- Reduce average cost

**Implementation:**
```python
from src.position.partial_exit_manager import PartialExitManager

exit_mgr = PartialExitManager(config)
exit_mgr.apply_partial_exits(position_id)
# Automatically closes portions at TP levels
```

## Risk Metrics

### Sharpe Ratio
```
Sharpe Ratio = (Return - Risk-Free Rate) / StdDev(Returns)
Interpretation: Higher is better (>1.0 is good)
```

### Profit Factor
```
Profit Factor = Total Wins / Total Losses
Interpretation: 1.5+ is acceptable, 2.0+ is good
```

### Drawdown
```
Drawdown = (Peak - Trough) / Peak
Max Drawdown = Largest peak-to-trough decline
```

### Win Rate
```
Win Rate = Wins / (Wins + Losses)
Interpretation: 50%+ is acceptable, 55%+ is good
```

## Monitoring & Alerts

### Real-Time Monitoring
```python
from src.monitoring.performance_monitor import PerformanceMonitor

monitor = PerformanceMonitor()
metrics = monitor.get_current_metrics()

if metrics.drawdown > metrics.max_drawdown_limit:
    alert("Max drawdown exceeded!")

if metrics.daily_loss > metrics.daily_loss_limit:
    circuit_breaker_triggered()
```

### Performance Alerts
```yaml
alerts:
  drawdown_warning: 0.10    # 10% drawdown warning
  drawdown_critical: 0.15   # 15% drawdown critical
  daily_loss_warning: 0.02  # 2% daily loss warning
  daily_loss_critical: 0.05 # 5% daily loss critical
```

## Best Practices

1. **Always Use Stops**
   - Every trade must have SL
   - Use fixed or ATR-based sizing
   - Test stops in backtest

2. **Risk-Reward Ratio**
   - Minimum 1:1 ratio
   - Prefer 1:2 ratio
   - Adjust timeframe for better ratios

3. **Position Sizing**
   - Start small (1-2% per trade)
   - Increase slowly as track record builds
   - Don't exceed account risk limits

4. **Correlation Management**
   - Monitor forex correlation
   - Reduce exposure to correlated pairs
   - Diversify across unc related assets

5. **Drawdown Control**
   - Set max drawdown limit (10-15%)
   - Reduce size when approaching limit
   - Full stop if limit exceeded

6. **Continuous Monitoring**
   - Check P&L regularly
   - Monitor drawdown daily
   - Review risk metrics weekly

7. **Documentation**
   - Log all risk decisions
   - Review failed risk checks
   - Improve thresholds based on data

## Example: Custom Risk Configuration

```yaml
risk_management:
  strategy: "aggressive"  # conservative, normal, aggressive
  
  position_limits:
    max_positions: 10
    max_position_size: 100000 USD
    max_daily_loss: 300 USD  # 3% of 10k account
    max_drawdown: 0.15
  
  position_sizing:
    method: kelly
    kelly_fraction: 0.25
    min_size: 0.01
    max_size: 1.0
  
  stops:
    type: "trailing"
    initial_distance: 50
    trailing_step: 10
    
  exits:
    use_partial_exits: true
    targets: [50, 100, 150]
    ratios: [0.3, 0.5, 0.2]

  correlations:
    max_correlation: 0.7
    correlation_check_interval: 1800  # 30 minutes
```

## Risk Adjustment

Dynamically adjust risk based on performance:

```python
from src.risk.correlation_adjuster import CorrelationAdjuster

adjuster = CorrelationAdjuster(config)

# Tighten stops if drawdown increases
new_stop = adjuster.adjust_stop_loss(
    current_stop=1.0800,
    drawdown_ratio=0.12
)

# Reduce position size if losses increase
new_size = adjuster.adjust_position_size(
    base_size=1000,
    recent_loss_ratio=0.08
)
```
