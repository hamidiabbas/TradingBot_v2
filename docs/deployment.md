# Deployment Guide

## Local Development

### Prerequisites
- Python 3.10+
- pip
- Virtual environment

### Setup

1. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your credentials
```

4. Initialize database:
```bash
python scripts/init_db.py
```

5. Run the bot:
```bash
python src/main.py
```

## Docker Deployment

### Prerequisites
- Docker
- Docker Compose

### Deploy

1. Configure environment:
```bash
cp .env.example .env
# Edit .env with your credentials
```

2. Start services:
```bash
docker-compose up -d
```

3. View logs:
```bash
docker-compose logs -f tradingbot
```

### Database Migration

```bash
docker-compose exec tradingbot alembic upgrade head
```

## Production Deployment

### Server Requirements
- Linux server (Ubuntu 20.04+)
- 4GB+ RAM
- 50GB+ SSD
- Stable internet connection
- GPU support (optional, for ML models)

### System Service (Systemd)

1. Copy service file:
```bash
sudo cp deployment/systemd/tradingbot.service /etc/systemd/system/
```

2. Edit and configure:
```bash
sudo nano /etc/systemd/system/tradingbot.service
```

3. Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable tradingbot
sudo systemctl start tradingbot
```

4. Monitor:
```bash
sudo systemctl status tradingbot
sudo journalctl -u tradingbot -f
```

### Nginx Reverse Proxy

Create `/etc/nginx/sites-available/tradingbot`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/tradingbot /etc/nginx/sites-enabled/
sudo systemctl reload nginx
```

### SSL/TLS Certificate

Using Let's Encrypt:

```bash
sudo certbot certonly --webroot -w /var/www/certbot -d your-domain.com
```

## Monitoring

### Logs
Monitor system logs:
```bash
tail -f logs/system/system_*.log
tail -f logs/errors/errors_*.log
tail -f logs/trading/trades_*.log
```

### Metrics
Access metrics:
```bash
curl http://localhost:8000/metrics
```

### Health Check
```bash
curl http://localhost:8000/health
```

## Backups

### State Backup
```bash
python scripts/backup_state.py --output state_backup_$(date +%Y%m%d).json
```

### Database Backup
```bash
pg_dump trading_bot > backup_$(date +%Y%m%d).sql
```

### Automated Backup
Add to crontab:
```bash
0 2 * * * /path/to/scripts/backup_state.py
0 3 * * * pg_dump trading_bot > /backups/backup_$(date +\%Y\%m\%d).sql
```

## Updates

### Update Dependencies
```bash
pip install -U -r requirements.txt
```

### Database Migration
```bash
alembic upgrade head
```

### Code Update
```bash
git pull
systemctl restart tradingbot
```

## Troubleshooting

### High CPU Usage
- Check indicator calculations
- Review ML model inference time
- Verify position monitoring frequency

### Memory Leaks
- Check for unclosed database connections
- Monitor pandas dataframe sizes
- Verify event listener cleanup

### MT5 Connection Issues
- Verify credentials in `.env`
- Check server connectivity
- Review MT5 logs
- Verify firewall rules

## Performance Optimization

### Database
- Enable connection pooling
- Use indexes on frequently queried columns
- Regular VACUUM for SQLite

### Caching
- Enable Redis for feature caching
- Set appropriate TTLs for cache entries
- Monitor Redis memory usage

### Indicators
- Use indicator caching
- Batch calculate indicators
- Precalculate on warmup

## Disaster Recovery

### State Recovery
On crash or restart:
```bash
python scripts/recover_state.py
```

This will:
1. Load latest state snapshot
2. Reconcile with MT5 positions
3. Resume trading from correct state

### Database Recovery
If database is corrupted:
```bash
python scripts/reset_db.py
```

Warning: This will reset all database state.
