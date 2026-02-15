"""
Technical Indicators
Common technical indicators for trading strategies.
Uses vectorized operations for performance.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional

from ..core.logger import LoggerMixin


class Indicators(LoggerMixin):
    """
    Technical indicator calculations.
    All methods are static for easy use across strategies.
    """
    
    @staticmethod
    def sma(data: pd.Series, period: int) -> pd.Series:
        """
        Simple Moving Average
        
        Args:
            data: Price series
            period: Moving average period
            
        Returns:
            SMA series
        """
        return data.rolling(window=period).mean()
    
    @staticmethod
    def ema(data: pd.Series, period: int) -> pd.Series:
        """
        Exponential Moving Average
        
        Args:
            data: Price series
            period: EMA period
            
        Returns:
            EMA series
        """
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """
        Relative Strength Index
        
        Args:
            data: Price series
            period: RSI period (default 14)
            
        Returns:
            RSI series (0-100)
        """
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def macd(
        data: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Moving Average Convergence Divergence
        
        Args:
            data: Price series
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period
            
        Returns:
            Tuple of (MACD line, Signal line, Histogram)
        """
        ema_fast = Indicators.ema(data, fast)
        ema_slow = Indicators.ema(data, slow)
        
        macd_line = ema_fast - ema_slow
        signal_line = Indicators.ema(macd_line, signal)
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(
        data: pd.Series,
        period: int = 20,
        std_dev: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Bollinger Bands
        
        Args:
            data: Price series
            period: Moving average period
            std_dev: Standard deviation multiplier
            
        Returns:
            Tuple of (Upper band, Middle band, Lower band)
        """
        middle = Indicators.sma(data, period)
        std = data.rolling(window=period).std()
        
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        
        return upper, middle, lower
    
    @staticmethod
    def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Average True Range
        
        Args:
            df: DataFrame with high, low, close columns
            period: ATR period
            
        Returns:
            ATR series
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def stochastic(
        df: pd.DataFrame,
        period: int = 14,
        smooth_k: int = 3,
        smooth_d: int = 3
    ) -> Tuple[pd.Series, pd.Series]:
        """
        Stochastic Oscillator
        
        Args:
            df: DataFrame with high, low, close columns
            period: Lookback period
            smooth_k: %K smoothing
            smooth_d: %D smoothing
            
        Returns:
            Tuple of (%K, %D)
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()
        
        k = 100 * (close - lowest_low) / (highest_high - lowest_low)
        k = k.rolling(window=smooth_k).mean()
        d = k.rolling(window=smooth_d).mean()
        
        return k, d
    
    @staticmethod
    def adx(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Average Directional Index
        
        Args:
            df: DataFrame with high, low, close columns
            period: ADX period
            
        Returns:
            ADX series
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        # Calculate +DM and -DM
        high_diff = high.diff()
        low_diff = -low.diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        # Calculate True Range
        tr = Indicators.atr(df, 1)  # Single period TR
        
        # Calculate smoothed +DI and -DI
        atr_period = tr.rolling(window=period).sum()
        plus_di = 100 * (plus_dm.rolling(window=period).sum() / atr_period)
        minus_di = 100 * (minus_dm.rolling(window=period).sum() / atr_period)
        
        # Calculate DX and ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx
    
    @staticmethod
    def pivot_points(df: pd.DataFrame) -> dict:
        """
        Calculate pivot points (daily)
        
        Args:
            df: DataFrame with high, low, close columns
            
        Returns:
            Dictionary with pivot, support, and resistance levels
        """
        high = df['high'].iloc[-1]
        low = df['low'].iloc[-1]
        close = df['close'].iloc[-1]
        
        pivot = (high + low + close) / 3
        
        r1 = 2 * pivot - low
        r2 = pivot + (high - low)
        r3 = high + 2 * (pivot - low)
        
        s1 = 2 * pivot - high
        s2 = pivot - (high - low)
        s3 = low - 2 * (high - pivot)
        
        return {
            'pivot': pivot,
            'r1': r1, 'r2': r2, 'r3': r3,
            's1': s1, 's2': s2, 's3': s3
        }
    
    @staticmethod
    def support_resistance(
        df: pd.DataFrame,
        window: int = 20,
        threshold: float = 0.02
    ) -> Tuple[list, list]:
        """
        Identify support and resistance levels
        
        Args:
            df: DataFrame with high, low, close columns
            window: Lookback window
            threshold: Minimum distance between levels (as ratio)
            
        Returns:
            Tuple of (support levels, resistance levels)
        """
        highs = df['high'].rolling(window=window).max()
        lows = df['low'].rolling(window=window).min()
        
        # Find local maxima and minima
        resistance_levels = []
        support_levels = []
        
        for i in range(window, len(df)):
            if df['high'].iloc[i] == highs.iloc[i]:
                # Check if level is unique (not too close to existing)
                level = df['high'].iloc[i]
                if not any(abs(level - r) / r < threshold for r in resistance_levels):
                    resistance_levels.append(level)
            
            if df['low'].iloc[i] == lows.iloc[i]:
                level = df['low'].iloc[i]
                if not any(abs(level - s) / s < threshold for s in support_levels):
                    support_levels.append(level)
        
        return sorted(support_levels), sorted(resistance_levels, reverse=True)
    
    @staticmethod
    def volume_profile(
        df: pd.DataFrame,
        bins: int = 20
    ) -> pd.Series:
        """
        Calculate volume profile
        
        Args:
            df: DataFrame with close and volume columns
            bins: Number of price bins
            
        Returns:
            Series with volume at each price level
        """
        price_range = df['close'].max() - df['close'].min()
        bin_size = price_range / bins
        
        df['price_bin'] = ((df['close'] - df['close'].min()) / bin_size).astype(int)
        volume_profile = df.groupby('price_bin')['volume'].sum()
        
        return volume_profile
    
    @staticmethod
    def vwap(df: pd.DataFrame) -> pd.Series:
        """
        Volume Weighted Average Price
        
        Args:
            df: DataFrame with high, low, close, volume columns
            
        Returns:
            VWAP series
        """
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        vwap = (typical_price * df['volume']).cumsum() / df['volume'].cumsum()
        
        return vwap
    
    @staticmethod
    def obv(df: pd.DataFrame) -> pd.Series:
        """
        On-Balance Volume
        
        Args:
            df: DataFrame with close and volume columns
            
        Returns:
            OBV series
        """
        obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
        return obv
    
    @staticmethod
    def momentum(data: pd.Series, period: int = 10) -> pd.Series:
        """
        Momentum indicator
        
        Args:
            data: Price series
            period: Lookback period
            
        Returns:
            Momentum series
        """
        return data.diff(period)
    
    @staticmethod
    def roc(data: pd.Series, period: int = 10) -> pd.Series:
        """
        Rate of Change
        
        Args:
            data: Price series
            period: Lookback period
            
        Returns:
            ROC series (percentage)
        """
        return ((data - data.shift(period)) / data.shift(period)) * 100


class SMCIndicators(LoggerMixin):
    """
    Smart Money Concepts (SMC) indicators
    Order blocks, Fair Value Gaps, liquidity zones, etc.
    """
    
    @staticmethod
    def identify_order_blocks(
        df: pd.DataFrame,
        lookback: int = 20
    ) -> dict:
        """
        Identify bullish and bearish order blocks
        
        Args:
            df: DataFrame with OHLC data
            lookback: Lookback period
            
        Returns:
            Dictionary with bullish and bearish order blocks
        """
        bullish_ob = []
        bearish_ob = []
        
        for i in range(lookback, len(df)):
            # Bullish order block: strong move up after consolidation
            if df['close'].iloc[i] > df['close'].iloc[i-1]:
                if df['low'].iloc[i-1] == df['low'].iloc[i-lookback:i].min():
                    bullish_ob.append({
                        'index': i-1,
                        'high': df['high'].iloc[i-1],
                        'low': df['low'].iloc[i-1]
                    })
            
            # Bearish order block: strong move down after consolidation
            if df['close'].iloc[i] < df['close'].iloc[i-1]:
                if df['high'].iloc[i-1] == df['high'].iloc[i-lookback:i].max():
                    bearish_ob.append({
                        'index': i-1,
                        'high': df['high'].iloc[i-1],
                        'low': df['low'].iloc[i-1]
                    })
        
        return {
            'bullish': bullish_ob,
            'bearish': bearish_ob
        }
    
    @staticmethod
    def identify_fvg(df: pd.DataFrame) -> dict:
        """
        Identify Fair Value Gaps (FVG)
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            Dictionary with bullish and bearish FVGs
        """
        bullish_fvg = []
        bearish_fvg = []
        
        for i in range(2, len(df)):
            # Bullish FVG: gap between candle[i-2] high and candle[i] low
            if df['low'].iloc[i] > df['high'].iloc[i-2]:
                bullish_fvg.append({
                    'index': i,
                    'top': df['low'].iloc[i],
                    'bottom': df['high'].iloc[i-2]
                })
            
            # Bearish FVG: gap between candle[i-2] low and candle[i] high
            if df['high'].iloc[i] < df['low'].iloc[i-2]:
                bearish_fvg.append({
                    'index': i,
                    'top': df['low'].iloc[i-2],
                    'bottom': df['high'].iloc[i]
                })
        
        return {
            'bullish': bullish_fvg,
            'bearish': bearish_fvg
        }
    
    @staticmethod
    def identify_liquidity_zones(
        df: pd.DataFrame,
        threshold: float = 0.001
    ) -> dict:
        """
        Identify liquidity grab zones
        
        Args:
            df: DataFrame with OHLC data
            threshold: Minimum wick size relative to body
            
        Returns:
            Dictionary with buy and sell side liquidity
        """
        buy_liquidity = []  # Below lows
        sell_liquidity = []  # Above highs
        
        for i in range(1, len(df)):
            body_size = abs(df['close'].iloc[i] - df['open'].iloc[i])
            
            # Lower wick (buy side liquidity)
            lower_wick = min(df['open'].iloc[i], df['close'].iloc[i]) - df['low'].iloc[i]
            if body_size > 0 and lower_wick / body_size > threshold:
                buy_liquidity.append({
                    'index': i,
                    'level': df['low'].iloc[i]
                })
            
            # Upper wick (sell side liquidity)
            upper_wick = df['high'].iloc[i] - max(df['open'].iloc[i], df['close'].iloc[i])
            if body_size > 0 and upper_wick / body_size > threshold:
                sell_liquidity.append({
                    'index': i,
                    'level': df['high'].iloc[i]
                })
        
        return {
            'buy_side': buy_liquidity,
            'sell_side': sell_liquidity
        }
