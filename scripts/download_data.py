"""Download historical market data"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def download_historical_data(symbol, start_date, end_date, timeframe):
    """Download historical OHLCV data"""
    print(f"Downloading {symbol} data from {start_date} to {end_date}")
    # Implementation will connect to MT5 and download data
    pass

if __name__ == "__main__":
    # Example: python scripts/download_data.py EURUSD 2024-01-01 2024-12-31 1h
    import argparse
    
    parser = argparse.ArgumentParser(description="Download historical market data")
    parser.add_argument("symbol", help="Trading symbol (e.g., EURUSD)")
    parser.add_argument("start_date", help="Start date (YYYY-MM-DD)")
    parser.add_argument("end_date", help="End date (YYYY-MM-DD)")
    parser.add_argument("--timeframe", default="1h", help="Timeframe (1m, 5m, 1h, 4h, 1d)")
    
    args = parser.parse_args()
    download_historical_data(args.symbol, args.start_date, args.end_date, args.timeframe)
