"""Run backtests"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def run_backtest(symbol, start_date, end_date, strategies):
    """Run backtest for specified parameters"""
    print(f"Running backtest for {symbol} from {start_date} to {end_date}")
    print(f"Strategies: {strategies}")
    # Implementation will run backtest engine
    pass

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run backtests")
    parser.add_argument("symbol", help="Trading symbol (e.g., EURUSD)")
    parser.add_argument("start_date", help="Start date (YYYY-MM-DD)")
    parser.add_argument("end_date", help="End date (YYYY-MM-DD)")
    parser.add_argument("--strategies", nargs="+", default=["ict_strategy"], 
                       help="Strategies to test")
    parser.add_argument("--timeframe", default="1h", help="Timeframe")
    
    args = parser.parse_args()
    run_backtest(args.symbol, args.start_date, args.end_date, args.strategies)
