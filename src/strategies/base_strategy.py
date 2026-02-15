"""
Base Strategy Class
All strategies (Grid, ICT, RTM, ML) inherit from this
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import pandas as pd
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Signal:
    """Trading Signal"""
    strategy_name: str
    signal_type: str  # 'BUY', 'SELL', 'CLOSE', 'MODIFY'
    symbol: str
    price: float
    confidence: float  # 0.0 to 1.0
    timestamp: datetime
    metadata: Dict = None  # Strategy-specific data
    
    def __str__(self):
        return f"{self.signal_type} {self.symbol} @ {self.price} ({self.confidence:.2%})"


class BaseStrategy(ABC):
    """
    Abstract Base Strategy
    
    All strategies must implement:
    - analyze(): Generate trading signals
    - get_position_size(): Calculate position sizing
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.name = self.__class__.__name__
        self.active = True
        
    @abstractmethod
    def analyze(self, data: pd.DataFrame, current_price: Dict[str, float]) -> List[Signal]:
        """
        Analyze market and generate signals
        
        Args:
            data: OHLCV DataFrame with indicators
            current_price: {'bid': float, 'ask': float}
            
        Returns:
            List of Signal objects
        """
        pass
    
    @abstractmethod
    def get_position_size(self, signal: Signal, account_balance: float) -> float:
        """
        Calculate position size for signal
        
        Args:
            signal: Trading signal
            account_balance: Current account balance
            
        Returns:
            Lot size
        """
        pass
    
    def validate_signal(self, signal: Signal) -> bool:
        """
        Validate signal before execution (can be overridden)
        
        Args:
            signal: Trading signal
            
        Returns:
            True if valid
        """
        if signal.confidence < 0.5:
            return False
        return True
    
    def get_risk_params(self, signal: Signal) -> Dict:
        """
        Get stop loss and take profit for signal (can be overridden)
        
        Args:
            signal: Trading signal
            
        Returns:
            {'sl': float, 'tp': float}
        """
        return {'sl': 0.0, 'tp': 0.0}
    
    def on_position_opened(self, position_data: Dict):
        """Called when position is opened (can be overridden)"""
        pass
    
    def on_position_closed(self, position_data: Dict):
        """Called when position is closed (can be overridden)"""
        pass
    
    def __repr__(self):
        return f"<{self.name} active={self.active}>"
