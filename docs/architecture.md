# Architecture Overview

## System Layers

The TradingBot_v2 is organized in 11 distinct layers, each handling specific responsibilities:

### Layer 1: External Data & Feeds
- **MT5 Feed**: Real-time price data and account information
- **News Feed**: Multi-source news aggregation
- **Economic Calendar**: Economic event monitoring
- **Sentiment Tracker**: Market sentiment aggregation

### Layer 2: Core System
- **Event Bus**: Central pub-sub messaging system
- **Configuration**: Centralized configuration management
- **Event Definitions**: 15+ event types
- **Type System**: TypedDicts for type safety

### Layer 3: Intelligence & Context
Combines technical and fundamental analysis:

**Technical Analysis**
- Regime detector (Trend/Range/Volatile)
- Trend strength analyzer (0-100 scale)
- Volatility clustering
- Session detection (Tokyo/London/NY)
- Symbol behavior analysis
- Correlation analysis

**Fundamental Analysis**
- News analysis and scoring
- Economic calendar monitoring
- Sentiment scoring
- Risk event filtering

**Unified Context**
- State machine for system states
- Context engine combining all inputs
- Performance tracking

### Layer 4-5: Data & Features
- **Pipeline**: Raw data → Features conversion
- **Feature Extractor**: 100+ technical features
- **Warmup Manager**: Indicator buffer initialization
- **Caching**: Optional Redis caching

### Layer 6: Technical Indicators
Comprehensive indicator library organized by type:
- **Trend**: MA, EMA, VWMA, DEMA, HMA, SuperTrend
- **Momentum**: RSI, Stochastic, MACD, CCI, ROC, Williams%R
- **Volatility**: ATR, Bollinger, Keltner, Donchian
- **Volume**: OBV, MFI, VWAP, Volume Profile

### Layer 7: Market Analysis
**ICT Market Structure**
- Break of Structure (BOS) & Change of Character (CHoCH)
- Order Block identification
- Fair Value Gap (FVG) detection
- Breaker Block identification
- Liquidity pool detection
- Strong move detection

**Chart Patterns**
- 50+ candlestick patterns
- Chart patterns (H&S, Triangles, Flags)
- Divergence detection

### Layer 8: Strategies
**Signal-Based Strategies**
- ICT strategy (Order Block + FVG)
- RTM/Quasimodo strategy
- Momentum/Trend following
- Breakout strategy
- Signal aggregator (ensemble)
- Orchestrator for parallel execution

**Portfolio-Managed Strategies**
- Grid trading
- Martingale strategy
- Hedge system

### Layer 9: ML Models
**Feature Engineering**
- Feature extraction
- Feature selection
- Technical features for ML

**Models**
- LSTM for sequence prediction
- Transformer (attention-based)
- XGBoost for feature importance
- Model ensemble
- Reinforcement Learning (DQN, PPO)

**Training & Inference**
- Training pipeline
- Cross-validation
- Real-time predictions
- Model degradation detection

### Layer 10: Risk Management (4 Levels)

**Level 0: Pre-Entry Filter**
- News-based filtering
- Fundamental checks
- Risk event detection

**Level 1: Pre-Trade Validation**
- Correlation checks
- Margin requirements
- Position limit validation

**Level 2: Portfolio-Level Risk**
- Maximum positions
- Correlation per pair limits
- Sector concentration limits

**Level 3: In-Trade Monitoring**
- Continuous monitoring
- Dynamic stop adjustments
- Loss limit enforcement
- Circuit breaker logic

**Supporting Components**
- Position sizing (Kelly, Fixed%, ATR-based)
- Correlation-based adjustments
- Drawdown monitoring
- Exposure calculation

### Layer 11: Execution & Position Management

**Execution**
- Smart Order Router (SOR)
- Signal-based executor
- Portfolio executor
- Fill monitoring
- Latency tracking
- Order state management
- Idempotency (duplicate prevention)

**Position Lifecycle**
- Entry phase
- Scaling phase
- Profit-taking phase
- Exit phase
- Recovery phase
- Trailing stops
- Reversal detection
- Partial exit management

### Layer 12: Portfolio Coordination
- Signal-based portfolio manager
- Portfolio strategy monitor
- Capital tracking
- Correlation management
- Exposure manager
- Dynamic capital allocator

### Layer 13: Feedback Loops
- Execution feedback (slippage, fills)
- Strategy performance feedback
- Risk violation feedback
- Market context feedback
- Correlation impact feedback

### Layer 14: State Persistence
- State snapshots (every minute)
- Crash recovery
- MT5 sync/reconciliation
- State manager

### Layer 15: Monitoring & Metrics
- System health monitoring
- Real-time performance metrics
- Per-strategy metrics
- Uptime tracking
- Metrics aggregation

## Data Flow

```
External Data
    ↓
Data Pipeline → Feature Extraction → Data Cache
    ↓
Core Event Bus (pub-sub)
    ↓
Intelligence Layer (Technical + Fundamental + Context)
    ↓
ML Models (LSTM, Transformer, XGBoost)
    ↓
Strategy Layer (ICT, RTM, Momentum, Breakout)
    ↓
Signal Aggregator (Ensemble voting)
    ↓
Risk Management (4-Level)
    ↓
Position Manager (Lifecycle)
    ↓
Execution (Smart Router → MT5 Orders)
    ↓
Feedback Loops ← State Persistence ← Monitoring
```

## Key Design Principles

1. **Modularity**: Each layer is independent and testable
2. **Event-Driven**: Pub-sub event bus for loose coupling
3. **Hierarchical Risk**: 4-level risk management ensures safety
4. **Real-Time Processing**: All components update in real-time
5. **Stateful Recovery**: Full state persistence for crash recovery
6. **Multi-Strategy**: Multiple strategies with intelligent aggregation
7. **Feedback Loops**: Continuous learning from execution results
8. **Scalability**: Designed for multi-symbol, multi-timeframe trading
