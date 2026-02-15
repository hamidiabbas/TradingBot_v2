# Troubleshooting Guide

## Common Issues

### MT5 Connection Issues

**Error: MT5 connection failed**

```
Solution:
1. Verify credentials in .env file
2. Check MT5 terminal is running
3. Ensure server address is correct
4. Check firewall/proxy settings
5. Run: python scripts/test_mt5.py
```

**Error: Permission denied for trading**

```
Solution:
1. Check MT5 account has trading permission
2. Verify account is not restricted
3. Check account type supports automated trading
4. Review MT5 account settings
```

### Database Issues

**Error: Database connection failed**

```
Solution:
1. Verify DATABASE_URL in .env
2. Check database service is running
3. Verify credentials for database
4. Check database permissions:
   - SQLite: file access permissions
   - PostgreSQL: user privileges
5. Run: python scripts/init_db.py
```

**Error: SQLAlchemy connection pool timeout**

```
Solution:
1. Increase pool_size in config.yaml
2. Reduce query complexity
3. Add connection pooling:
   pool_size: 20
   max_overflow: 40
4. Monitor active connections
```

### Indicator & Feature Calculation

**Error: Insufficient data for indicator calculation**

```
Solution:
1. Increase warmup period in config
2. Load more historical data
3. Check WarmupManager threshold:
   warmup = WarmupManager(indicator_lookback=300)
4. Run: python scripts/download_data.py EURUSD 2024-01-01 2024-12-31
```

**Error: NaN values in features**

```
Solution:
1. Verify OHLCV data quality
2. Handle edge cases (divide by zero)
3. Use fillna() for missing values
4. Check volume is non-zero
5. Review indicator parameters
```

### Risk Management Issues

**Error: Position exceeds risk limit**

```
Solution:
1. Reduce position size
2. Review risk configuration
3. Check correlation calculations
4. Verify margin requirements
5. See risk management documentation
```

**Error: Circuit breaker activated**

```
Solution:
1. Review drawdown limit setting
2. Check daily loss total
3. Analyze triggering trades
4. Update risk parameters if needed
5. Manually reset if appropriate
```

### Performance Issues

**High CPU Usage**

```
Solutions:
1. Disable unnecessary indicators
2. Reduce monitoring frequency
3. Batch process instead of real-time
4. Use indicator caching
5. Profile with: python -m cProfile -s cumtime src/main.py
```

**High Memory Usage**

```
Solutions:
1. Reduce feature storage window
2. Limit historical data loaded
3. Clear old snapshots/logs
4. Monitor pandas dataframe sizes
5. Check for memory leaks:
   python -m tracemalloc src/main.py
```

**Slow Order Execution**

```
Solutions:
1. Review Smart Order Router logic
2. Check MT5 server latency
3. Optimize order parameters
4. Use faster execution paths
5. Monitor latency_tracker logs
```

### Backtesting Issues

**Error: Backtest crashes on start**

```
Solution:
1. Verify data files exist
2. Check date format (YYYY-MM-DD)
3. Ensure sufficient data coverage
4. Review strategy parameters
5. Check memory requirements
```

**Unrealistic backtest results**

```
Solutions:
1. Enable slippage modeling
2. Verify fill model settings
3. Check commission calculation
4. Review spread assumptions
5. Compare with paper trading results
```

### Configuration Issues

**Error: Invalid configuration**

```
Solution:
1. Validate YAML syntax
2. Check all required fields present
3. Verify parameter ranges
4. Review example configs
5. Run: python -c "from src.core.config import Config; Config()"
```

**Strategy not executing**

```
Solution:
1. Check strategy enabled in config
2. Verify strategy parameters
3. Review signal generation logic
4. Check signal aggregator weights
5. Monitor event logs
```

### ML Model Issues

**Error: Model loading failed**

```
Solution:
1. Verify model file exists
2. Check model format (pth, pkl, h5)
3. Ensure PyTorch/TensorFlow installed
4. Retrain if model corrupted
5. Check model version compatibility
```

**Poor model predictions**

```
Solutions:
1. Retrain with recent data
2. Review feature importance
3. Check for data drift
4. Verify train/test split
5. Tune hyperparameters
```

## Debugging Techniques

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Or in config.yaml
logging:
  level: DEBUG
```

### Interactive Debugging

```bash
python -m pdb src/main.py
# Use: n (next), s (step), c (continue), l (list), p (print)
```

### Data Inspection

```python
import pandas as pd
df = pd.read_csv('logs/system/system_latest.log')
df.head()  # View latest entries
```

### Performance Profiling

```bash
python -m cProfile -s cumtime -o profile.stats src/main.py
python -c "import pstats; p = pstats.Stats('profile.stats'); p.sort_stats('cumulative').print_stats(20)"
```

### Memory Profiling

```bash
pip install memory-profiler
python -m memory_profiler src/main.py
```

## Recovery Procedures

### Crash Recovery

```bash
# 1. Check latest state snapshot
ls -lt state/snapshots/

# 2. Recover from snapshot
python scripts/recover_state.py state/snapshots/state_latest.json

# 3. Verify positions match MT5
# 4. Restart bot
python src/main.py
```

### Database Recovery

```bash
# 1. Backup current database
cp trading_bot.db trading_bot.db.backup

# 2. Check database integrity
sqlite3 trading_bot.db ".schema"

# 3. If corrupted, reset and rebuild
python scripts/reset_db.py
python scripts/init_db.py

# 4. Restore from backup if needed
cp trading_bot.db.backup trading_bot.db
```

### Full System Reset

```bash
# Warning: This will reset all trading state
1. Close all positions manually in MT5
2. Stop trading bot
3. Backup current database and logs
4. python scripts/reset_db.py
5. python scripts/init_db.py
6. Delete state snapshots: rm -rf state/snapshots/*
7. Restart trading bot
```

## Getting Help

1. **Check logs**
   ```bash
   tail -f logs/errors/errors_latest.log
   tail -f logs/system/system_latest.log
   ```

2. **Review documentation**
   - [Architecture](architecture.md)
   - [Configuration](configuration.md)
   - [API Reference](api.md)

3. **Check GitHub Issues**
   - Search for similar issues
   - Provide logs and configuration (sanitized)

4. **Enable verbose logging**
   - Set `log_level: DEBUG` in config
   - Include relevant log excerpts in bug report
