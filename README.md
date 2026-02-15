# TradingBot_v2 - Advanced Trading System

A sophisticated, production-ready trading bot with multi-layered risk management, machine learning integration, and advanced market analysis.

## Architecture

The system follows a layered architecture:

1. **External Layer** - MT5 feeds, news, calendar, sentiment
2. **Core Layer** - Events, configuration, types
3. **Intelligence Layer** - Technical & fundamental analysis
4. **Data Layer** - Pipeline, features, caching
5. **Analysis Layer** - Market structure, patterns
6. **Strategy Layer** - Signal-based & portfolio-managed strategies
7. **ML Layer** - Models, training, inference
8. **Risk Management** - 4-level risk system
9. **Execution** - Smart routing and order management
10. **Position Management** - Lifecycle, scaling, exits
11. **Monitoring & State** - Persistence, recovery, metrics

## Features

- **100+ Technical Indicators** across trend, momentum, volatility, and volume
- **ICT Market Structure** analysis (BOS, CHoCH, Order Blocks, FVG)
- **Multi-Signal Strategy Ensemble** with intelligent aggregation
- **Advanced Risk Management** with 4-level hierarchical system
- **Machine Learning** integration (LSTM, Transformer, XGBoost, RL)
- **Real-time Performance Tracking** and analytics
- **Crash Recovery** and state persistence
- **Comprehensive Backtesting** engine
- **Portfolio Correlation** management

## Quick Start

1. Install dependencies:
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

2. Configure your settings:
   \`\`\`bash
   cp config/config.example.yaml config/config.yaml
   # Edit config/config.yaml with your settings
   \`\`\`

3. Initialize the database:
   \`\`\`bash
   python scripts/init_db.py
   \`\`\`

4. Run the trading bot:
   \`\`\`bash
   python src/main.py
   \`\`\`

## Documentation

- [Architecture](docs/architecture.md) - Deep dive into system design
- [Configuration](docs/configuration.md) - Configuration guide
- [Strategies](docs/strategies.md) - Strategy development
- [Risk Management](docs/risk_management.md) - Risk setup and management
- [Deployment](docs/deployment.md) - Production deployment
- [API Reference](docs/api.md) - API documentation
- [Troubleshooting](docs/troubleshooting.md) - Common issues and solutions

## Testing

Run the test suite:

\`\`\`bash
pytest
\`\`\`

## License

MIT License - See LICENSE file for details
