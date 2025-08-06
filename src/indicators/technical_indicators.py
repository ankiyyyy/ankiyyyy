"""
Technical Indicators

This module provides various technical analysis indicators for the multi-asset indicator.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
import logging


class TechnicalIndicators:
    """
    Calculate various technical indicators for financial time series.
    
    Includes:
    - Moving averages
    - Momentum indicators (RSI, MACD)
    - Volatility indicators (Bollinger Bands)
    - Trend indicators
    - Volume indicators
    """
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def calculate_sma(self, prices: pd.Series, window: int) -> pd.Series:
        """
        Calculate Simple Moving Average.
        
        Args:
            prices: Price series
            window: Moving average window
            
        Returns:
            SMA series
        """
        try:
            return prices.rolling(window=window).mean()
        except Exception as e:
            self.logger.error(f"Failed to calculate SMA: {str(e)}")
            return pd.Series(index=prices.index, dtype=float)
    
    def calculate_ema(self, prices: pd.Series, window: int) -> pd.Series:
        """
        Calculate Exponential Moving Average.
        
        Args:
            prices: Price series
            window: Moving average window
            
        Returns:
            EMA series
        """
        try:
            return prices.ewm(span=window).mean()
        except Exception as e:
            self.logger.error(f"Failed to calculate EMA: {str(e)}")
            return pd.Series(index=prices.index, dtype=float)
    
    def calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index.
        
        Args:
            prices: Price series
            window: RSI window (default 14)
            
        Returns:
            RSI series
        """
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
            
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            return rsi
            
        except Exception as e:
            self.logger.error(f"Failed to calculate RSI: {str(e)}")
            return pd.Series(index=prices.index, dtype=float)
    
    def calculate_macd(self, prices: pd.Series, fast: int = 12, 
                      slow: int = 26, signal: int = 9) -> Dict[str, pd.Series]:
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        Args:
            prices: Price series
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line EMA period
            
        Returns:
            Dictionary with MACD, signal, and histogram series
        """
        try:
            ema_fast = self.calculate_ema(prices, fast)
            ema_slow = self.calculate_ema(prices, slow)
            
            macd_line = ema_fast - ema_slow
            signal_line = self.calculate_ema(macd_line, signal)
            histogram = macd_line - signal_line
            
            return {
                'macd': macd_line,
                'signal': signal_line,
                'histogram': histogram
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate MACD: {str(e)}")
            return {
                'macd': pd.Series(index=prices.index, dtype=float),
                'signal': pd.Series(index=prices.index, dtype=float),
                'histogram': pd.Series(index=prices.index, dtype=float)
            }
    
    def calculate_bollinger_bands(self, prices: pd.Series, window: int = 20, 
                                 num_std: float = 2.0) -> Dict[str, pd.Series]:
        """
        Calculate Bollinger Bands.
        
        Args:
            prices: Price series
            window: Moving average window
            num_std: Number of standard deviations
            
        Returns:
            Dictionary with upper, middle, and lower bands
        """
        try:
            middle_band = self.calculate_sma(prices, window)
            std = prices.rolling(window=window).std()
            
            upper_band = middle_band + (std * num_std)
            lower_band = middle_band - (std * num_std)
            
            return {
                'upper': upper_band,
                'middle': middle_band,
                'lower': lower_band
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate Bollinger Bands: {str(e)}")
            return {
                'upper': pd.Series(index=prices.index, dtype=float),
                'middle': pd.Series(index=prices.index, dtype=float),
                'lower': pd.Series(index=prices.index, dtype=float)
            }
    
    def calculate_stochastic(self, high: pd.Series, low: pd.Series, 
                           close: pd.Series, k_window: int = 14, 
                           d_window: int = 3) -> Dict[str, pd.Series]:
        """
        Calculate Stochastic Oscillator.
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            k_window: %K window
            d_window: %D window
            
        Returns:
            Dictionary with %K and %D series
        """
        try:
            lowest_low = low.rolling(window=k_window).min()
            highest_high = high.rolling(window=k_window).max()
            
            k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
            d_percent = k_percent.rolling(window=d_window).mean()
            
            return {
                'k_percent': k_percent,
                'd_percent': d_percent
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate Stochastic: {str(e)}")
            return {
                'k_percent': pd.Series(index=close.index, dtype=float),
                'd_percent': pd.Series(index=close.index, dtype=float)
            }
    
    def calculate_atr(self, high: pd.Series, low: pd.Series, 
                     close: pd.Series, window: int = 14) -> pd.Series:
        """
        Calculate Average True Range (ATR).
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            window: ATR window
            
        Returns:
            ATR series
        """
        try:
            prev_close = close.shift(1)
            
            tr1 = high - low
            tr2 = abs(high - prev_close)
            tr3 = abs(low - prev_close)
            
            true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr = true_range.rolling(window=window).mean()
            
            return atr
            
        except Exception as e:
            self.logger.error(f"Failed to calculate ATR: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def calculate_adx(self, high: pd.Series, low: pd.Series, 
                     close: pd.Series, window: int = 14) -> Dict[str, pd.Series]:
        """
        Calculate Average Directional Index (ADX).
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            window: ADX window
            
        Returns:
            Dictionary with ADX, +DI, and -DI series
        """
        try:
            # Calculate True Range
            atr = self.calculate_atr(high, low, close, window)
            
            # Calculate Directional Movements
            up_move = high - high.shift(1)
            down_move = low.shift(1) - low
            
            plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
            minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
            
            plus_dm = pd.Series(plus_dm, index=high.index)
            minus_dm = pd.Series(minus_dm, index=high.index)
            
            # Calculate Directional Indicators
            plus_di = 100 * (plus_dm.rolling(window=window).mean() / atr)
            minus_di = 100 * (minus_dm.rolling(window=window).mean() / atr)
            
            # Calculate ADX
            dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
            adx = dx.rolling(window=window).mean()
            
            return {
                'adx': adx,
                'plus_di': plus_di,
                'minus_di': minus_di
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate ADX: {str(e)}")
            return {
                'adx': pd.Series(index=close.index, dtype=float),
                'plus_di': pd.Series(index=close.index, dtype=float),
                'minus_di': pd.Series(index=close.index, dtype=float)
            }
    
    def calculate_williams_r(self, high: pd.Series, low: pd.Series, 
                           close: pd.Series, window: int = 14) -> pd.Series:
        """
        Calculate Williams %R.
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            window: Williams %R window
            
        Returns:
            Williams %R series
        """
        try:
            highest_high = high.rolling(window=window).max()
            lowest_low = low.rolling(window=window).min()
            
            williams_r = -100 * ((highest_high - close) / (highest_high - lowest_low))
            
            return williams_r
            
        except Exception as e:
            self.logger.error(f"Failed to calculate Williams %R: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def calculate_cci(self, high: pd.Series, low: pd.Series, 
                     close: pd.Series, window: int = 20) -> pd.Series:
        """
        Calculate Commodity Channel Index (CCI).
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            window: CCI window
            
        Returns:
            CCI series
        """
        try:
            typical_price = (high + low + close) / 3
            sma_tp = typical_price.rolling(window=window).mean()
            mad = typical_price.rolling(window=window).apply(
                lambda x: np.mean(np.abs(x - x.mean()))
            )
            
            cci = (typical_price - sma_tp) / (0.015 * mad)
            
            return cci
            
        except Exception as e:
            self.logger.error(f"Failed to calculate CCI: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def calculate_momentum(self, prices: pd.Series, window: int = 10) -> pd.Series:
        """
        Calculate Price Momentum.
        
        Args:
            prices: Price series
            window: Momentum window
            
        Returns:
            Momentum series
        """
        try:
            momentum = prices / prices.shift(window) - 1
            return momentum * 100  # Convert to percentage
            
        except Exception as e:
            self.logger.error(f"Failed to calculate momentum: {str(e)}")
            return pd.Series(index=prices.index, dtype=float)
    
    def calculate_roc(self, prices: pd.Series, window: int = 10) -> pd.Series:
        """
        Calculate Rate of Change (ROC).
        
        Args:
            prices: Price series
            window: ROC window
            
        Returns:
            ROC series
        """
        try:
            roc = ((prices - prices.shift(window)) / prices.shift(window)) * 100
            return roc
            
        except Exception as e:
            self.logger.error(f"Failed to calculate ROC: {str(e)}")
            return pd.Series(index=prices.index, dtype=float)
    
    def calculate_obv(self, close: pd.Series, volume: pd.Series) -> pd.Series:
        """
        Calculate On-Balance Volume (OBV).
        
        Args:
            close: Close price series
            volume: Volume series
            
        Returns:
            OBV series
        """
        try:
            price_change = close.diff()
            obv_values = []
            obv = 0
            
            for i in range(len(price_change)):
                if i == 0 or pd.isna(price_change.iloc[i]):
                    obv_values.append(obv)
                elif price_change.iloc[i] > 0:
                    obv += volume.iloc[i]
                    obv_values.append(obv)
                elif price_change.iloc[i] < 0:
                    obv -= volume.iloc[i]
                    obv_values.append(obv)
                else:
                    obv_values.append(obv)
            
            return pd.Series(obv_values, index=close.index)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate OBV: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def calculate_vwap(self, high: pd.Series, low: pd.Series, 
                      close: pd.Series, volume: pd.Series) -> pd.Series:
        """
        Calculate Volume Weighted Average Price (VWAP).
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            volume: Volume series
            
        Returns:
            VWAP series
        """
        try:
            typical_price = (high + low + close) / 3
            vwap = (typical_price * volume).cumsum() / volume.cumsum()
            
            return vwap
            
        except Exception as e:
            self.logger.error(f"Failed to calculate VWAP: {str(e)}")
            return pd.Series(index=close.index, dtype=float)
    
    def calculate_support_resistance(self, high: pd.Series, low: pd.Series, 
                                   window: int = 20) -> Dict[str, float]:
        """
        Calculate support and resistance levels.
        
        Args:
            high: High price series
            low: Low price series
            window: Lookback window
            
        Returns:
            Dictionary with support and resistance levels
        """
        try:
            recent_high = high.tail(window)
            recent_low = low.tail(window)
            
            # Simple support/resistance calculation
            resistance = recent_high.max()
            support = recent_low.min()
            
            # Calculate pivot levels
            pivot = (recent_high.iloc[-1] + recent_low.iloc[-1] + recent_high.iloc[-1]) / 3
            
            return {
                'support': support,
                'resistance': resistance,
                'pivot': pivot,
                'r1': 2 * pivot - recent_low.iloc[-1],
                's1': 2 * pivot - recent_high.iloc[-1]
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate support/resistance: {str(e)}")
            return {'support': 0, 'resistance': 0, 'pivot': 0, 'r1': 0, 's1': 0}
    
    def calculate_trend_strength(self, prices: pd.Series, 
                               short_window: int = 20, 
                               long_window: int = 50) -> Dict[str, Any]:
        """
        Calculate trend strength indicators.
        
        Args:
            prices: Price series
            short_window: Short-term moving average window
            long_window: Long-term moving average window
            
        Returns:
            Dictionary with trend indicators
        """
        try:
            sma_short = self.calculate_sma(prices, short_window)
            sma_long = self.calculate_sma(prices, long_window)
            
            # Trend direction
            current_price = prices.iloc[-1]
            trend_direction = 'Up' if current_price > sma_short.iloc[-1] > sma_long.iloc[-1] else \
                             'Down' if current_price < sma_short.iloc[-1] < sma_long.iloc[-1] else \
                             'Sideways'
            
            # Trend strength (0-100)
            price_vs_sma_short = (current_price - sma_short.iloc[-1]) / sma_short.iloc[-1] * 100
            sma_slope = (sma_short.iloc[-1] - sma_short.iloc[-5]) / sma_short.iloc[-5] * 100
            
            trend_strength = min(100, abs(price_vs_sma_short) + abs(sma_slope))
            
            return {
                'trend_direction': trend_direction,
                'trend_strength': trend_strength,
                'price_vs_sma_short': price_vs_sma_short,
                'sma_slope': sma_slope
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate trend strength: {str(e)}")
            return {
                'trend_direction': 'Unknown',
                'trend_strength': 0,
                'price_vs_sma_short': 0,
                'sma_slope': 0
            }
    
    def calculate_technical_summary(self, high: pd.Series, low: pd.Series, 
                                  close: pd.Series, volume: pd.Series = None) -> Dict[str, Any]:
        """
        Calculate a comprehensive technical analysis summary.
        
        Args:
            high: High price series
            low: Low price series
            close: Close price series
            volume: Volume series (optional)
            
        Returns:
            Dictionary with technical summary
        """
        try:
            summary = {}
            
            # Basic indicators
            summary['rsi'] = self.calculate_rsi(close).iloc[-1]
            summary['macd'] = self.calculate_macd(close)
            summary['bollinger'] = self.calculate_bollinger_bands(close)
            
            # Current position relative to Bollinger Bands
            current_price = close.iloc[-1]
            bb_upper = summary['bollinger']['upper'].iloc[-1]
            bb_lower = summary['bollinger']['lower'].iloc[-1]
            bb_middle = summary['bollinger']['middle'].iloc[-1]
            
            if current_price > bb_upper:
                bb_position = 'Above Upper Band'
            elif current_price < bb_lower:
                bb_position = 'Below Lower Band'
            elif current_price > bb_middle:
                bb_position = 'Above Middle'
            else:
                bb_position = 'Below Middle'
            
            summary['bollinger_position'] = bb_position
            
            # Trend analysis
            summary['trend'] = self.calculate_trend_strength(close)
            
            # Support and resistance
            summary['levels'] = self.calculate_support_resistance(high, low)
            
            # Volume analysis (if available)
            if volume is not None and not volume.empty:
                summary['obv'] = self.calculate_obv(close, volume).iloc[-1]
                summary['vwap'] = self.calculate_vwap(high, low, close, volume).iloc[-1]
            
            # Overall technical signal
            signals = []
            
            # RSI signal
            rsi_val = summary['rsi']
            if rsi_val > 70:
                signals.append('Overbought')
            elif rsi_val < 30:
                signals.append('Oversold')
            else:
                signals.append('Neutral')
            
            # MACD signal
            macd_val = summary['macd']['macd'].iloc[-1]
            signal_val = summary['macd']['signal'].iloc[-1]
            if macd_val > signal_val:
                signals.append('Bullish')
            else:
                signals.append('Bearish')
            
            # Trend signal
            if summary['trend']['trend_direction'] == 'Up':
                signals.append('Uptrend')
            elif summary['trend']['trend_direction'] == 'Down':
                signals.append('Downtrend')
            else:
                signals.append('Sideways')
            
            summary['signals'] = signals
            summary['overall_signal'] = max(set(signals), key=signals.count)  # Most common signal
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to calculate technical summary: {str(e)}")
            return {}