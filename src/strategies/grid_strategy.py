"""
Grid Trading Strategy
Buy at support levels, sell at resistance levels
"""

from typing import Dict, List
import pandas as pd
import numpy as np
from datetime import datetime

from .base_strategy import BaseStrategy, Signal


class GridStrategy(BaseStrategy):
    """
    Grid Trading Strategy
    
    Config params:
        grid_levels: int - Number of grid levels (default: 10)
        grid_spacing: float - Space between grids in price units (default: 0.001)
        base_lot_size: float - Lot size per grid (default: 0.01)
        max_positions: int - Maximum open positions (default: 20)
        grid_range: str - 'auto' or 'manual' (default: 'auto')
        manual_upper: float - Manual upper bound (if manual)
        manual_lower: float - Manual lower bound (if manual)
    """
    
    def __init__(self, config: Dict):
        super().__init__(config)
        
        # Grid parameters
        self.grid_levels = config.get('grid_levels', 10)
        self.grid_spacing = config.get('grid_spacing', 0.001)
        self.base_lot_size = config.get('base_lot_size', 0.01)
        self.max_positions = config.get('max_positions', 20)
        self.grid_range = config.get('grid_range', 'auto')
        
        # Grid state
        self.buy_levels = []
        self.sell_levels = []
        self.center_price = None
        self.initialized = False
        
    def analyze(self, data: pd.DataFrame, current_price: Dict[str, float]) -> List[Signal]:
        """
        Analyze and generate grid trading signals
        
        Args:
            data: OHLCV data with indicators
            current_price: Current bid/ask prices
            
        Returns:
            List of signals
        """
        signals = []
        
        if data is None or len(data) < 50:
            return signals
        
        # Initialize grid levels
        if not self.initialized:
            self._initialize_grid(data, current_price)
        
        current_bid = current_price['bid']
        current_ask = current_price['ask']
        
        # Check buy levels
        for level in self.buy_levels:
            if current_ask <= level and not self._is_level_filled(level, 'buy'):
                signal = Signal(
                    strategy_name=self.name,
                    signal_type='BUY',
                    symbol=self.config.get('symbol', 'EURUSD'),
                    price=current_ask,
                    confidence=0.8,
                    timestamp=datetime.now(),
                    metadata={
                        'grid_level': level,
                        'grid_type': 'buy',
                        'tp_level': level + (self.grid_spacing * 2)
                    }
                )
                signals.append(signal)
        
        # Check sell levels
        for level in self.sell_levels:
            if current_bid >= level and not self._is_level_filled(level, 'sell'):
                signal = Signal(
                    strategy_name=self.name,
                    signal_type='SELL',
                    symbol=self.config.get('symbol', 'EURUSD'),
                    price=current_bid,
                    confidence=0.8,
                    timestamp=datetime.now(),
                    metadata={
                        'grid_level': level,
                        'grid_type': 'sell',
                        'tp_level': level - (self.grid_spacing * 2)
                    }
                )
                signals.append(signal)
        
        return signals
    
    def _initialize_grid(self, data: pd.DataFrame, current_price: Dict[str, float]):
        """Initialize grid levels based on market data"""
        
        if self.grid_range == 'manual':
            upper = self.config.get('manual_upper')
            lower = self.config.get('manual_lower')
            self.center_price = (upper + lower) / 2
        else:
            # Auto: Use recent high/low
            lookback = min(100, len(data))
            recent_data = data.tail(lookback)
            
            high = recent_data['high'].max()
            low = recent_data['low'].min()
            self.center_price = (current_price['bid'] + current_price['ask']) / 2
            
            # Adjust if needed
            if self.center_price > high or self.center_price < low:
                self.center_price = (high + low) / 2
        
        # Generate grid levels
        half_levels = self.grid_levels // 2
        
        self.buy_levels = [
            self.center_price - (i * self.grid_spacing)
            for i in range(1, half_levels + 1)
        ]
        
        self.sell_levels = [
            self.center_price + (i * self.grid_spacing)
            for i in range(1, half_levels + 1)
        ]
        
        self.initialized = True
        
        print(f"\n{'='*60}")
        print(f"GRID INITIALIZED")
        print(f"{'='*60}")
        print(f"Center Price: {self.center_price:.5f}")
        print(f"Buy Levels: {len(self.buy_levels)} levels from {min(self.buy_levels):.5f} to {max(self.buy_levels):.5f}")
        print(f"Sell Levels: {len(self.sell_levels)} levels from {min(self.sell_levels):.5f} to {max(self.sell_levels):.5f}")
        print(f"Grid Spacing: {self.grid_spacing:.5f}")
        print(f"{'='*60}\n")
    
    def _is_level_filled(self, level: float, direction: str) -> bool:
        """Check if grid level already has position (implement with position manager)"""
        # TODO: Check with PositionManager if level is filled
        # For now, return False (always allow new positions)
        return False
    
    def get_position_size(self, signal: Signal, account_balance: float) -> float:
        """Calculate position size"""
        return self.base_lot_size
    
    def get_risk_params(self, signal: Signal) -> Dict:
        """Get TP/SL for grid signal"""
        metadata = signal.metadata or {}
        
        tp = metadata.get('tp_level', 0.0)
        
        return {
            'sl': 0.0,  # Grid trading typically no SL
            'tp': tp
        }
    
    def recalculate_grid(self, current_price: Dict[str, float]):
        """Recalculate grid if price moves significantly"""
        current_mid = (current_price['bid'] + current_price['ask']) / 2
        
        # If price moved more than 50% of grid range, recalculate
        grid_range = self.grid_spacing * self.grid_levels
        if abs(current_mid - self.center_price) > (grid_range * 0.5):
            print(f"⚠️  Price moved significantly, recalculating grid...")
            self.initialized = False


if __name__ == "__main__":
    # Test Grid Strategy
    config = {
        'symbol': 'EURUSD',
        'grid_levels': 10,
        'grid_spacing': 0.0010,  # 10 pips
        'base_lot_size': 0.01,
        'max_positions': 20
    }
    
    grid = GridStrategy(config)
    print(f"✅ Grid Strategy Created: {grid}")
    
    # Simulate data
    test_data = pd.DataFrame({
        'open': [1.1000] * 100,
        'high': [1.1100] * 100,
        'low': [1.0900] * 100,
        'close': [1.1000] * 100,
        'volume': [1000] * 100
    })
    
    current_price = {'bid': 1.1000, 'ask': 1.1002}
    
    signals = grid.analyze(test_data, current_price)
    print(f"\nGenerated {len(signals)} signals")
    for sig in signals:
        print(f"  {sig}")
