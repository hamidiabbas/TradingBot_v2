# Configuration Guide

## Environment Setup

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
MT5_LOGIN=your_login
MT5_PASSWORD=your_password
MT5_SERVER=your_server
DATABASE_URL=sqlite:///trading_bot.db
REDIS_HOST=localhost
REDIS_PORT=6379
LOG_LEVEL=INFO
```

## Main Configuration

Copy and customize the main config:

```bash
cp config/config.example.yaml config/config.yaml
```

### Key Configuration Options

**Trading Settings**
- `initial_capital`: Starting trading capital
- `max_concurrent_positions`: Maximum open positions
- `symbols`: List of trading symbols

**Risk Management**
- `max_daily_loss`: Daily loss limit (fraction)
- `max_drawdown`: Maximum drawdown allowed
- `max_position_risk`: Risk per position
- `max_correlation_threshold`: Max correlation allowed

**Strategies**
- `enabled`: Which strategies to activate
- `weights`: Ensemble weights for signal aggregation

## Strategy Configuration

```bash
cp config/strategies.example.yaml config/strategies.yaml
```

Each strategy can be configured with:
- `enabled`: Turn on/off
- `timeframe`: Candle timeframe
- `parameters`: Strategy-specific parameters

## Risk Configuration

```bash
cp config/risk.example.yaml config/risk.yaml
```

Configure the 4-level risk management system:
- Level 0: Pre-entry filters
- Level 1: Pre-trade validation
- Level 2: Portfolio checks
- Level 3: In-trade monitoring

## Session Schedules

```bash
cp config/session_schedules.example.yaml config/session_schedules.yaml
```

Define trading sessions, market hours, and holidays.

## Database Setup

Initialize the database schema:

```bash
python scripts/init_db.py
```

Supports:
- SQLite (default, development)
- PostgreSQL (production)
- MySQL (optional)

Configure via `DATABASE_URL` in `.env`

## Logging Configuration

Logging is configured in `config.yaml`:

```yaml
logging:
  level: INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
  format: json  # json or text
  file_retention_days: 30
```

Log files are stored in:
- `logs/trading/`: Trading event logs
- `logs/system/`: System logs
- `logs/errors/`: Error logs
- `logs/audit/`: Audit trail

## Redis Cache (Optional)

For improved performance, enable Redis caching:

```yaml
redis:
  host: localhost
  port: 6379
  db: 0
  enabled: true
```

Start Redis:

```bash
redis-server
```

## Docker Deployment

Configure through environment variables in `docker-compose.yml`:

```bash
docker-compose up -d
```

This starts:
- TradingBot service
- PostgreSQL database
- Redis cache

## Validation

Check your configuration:

```bash
python -c "from src.core.config import Config; c = Config(); print('Config OK')"
```
