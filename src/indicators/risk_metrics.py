"""
Risk Metrics

This module provides various risk calculation methods for the multi-asset indicator.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from scipy import stats
import logging


class RiskMetrics:
    """
    Calculate various risk metrics for financial time series data.
    
    Includes:
    - Volatility measures
    - Value at Risk (VaR)
    - Maximum Drawdown
    - Sharpe Ratio
    - Beta calculations
    - Correlation analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def calculate_volatility(self, returns: pd.Series, 
                           window: Optional[int] = None,
                           annualize: bool = True) -> float:
        """
        Calculate volatility of returns.
        
        Args:
            returns: Series of returns
            window: Rolling window (None for full period)
            annualize: Whether to annualize the volatility
            
        Returns:
            Volatility value
        """
        try:
            if returns.empty:
                return 0.0
            
            if window:
                vol = returns.rolling(window=window).std().iloc[-1]
            else:
                vol = returns.std()
            
            if annualize:
                # Assume 252 trading days per year
                vol = vol * np.sqrt(252)
            
            return vol if not np.isnan(vol) else 0.0
            
        except Exception as e:
            self.logger.error(f"Failed to calculate volatility: {str(e)}")
            return 0.0
    
    def calculate_var(self, returns: pd.Series, confidence_level: float = 0.05,
                     method: str = 'historical') -> float:
        """
        Calculate Value at Risk (VaR).
        
        Args:
            returns: Series of returns
            confidence_level: Confidence level (default 5% for 95% VaR)
            method: 'historical' or 'parametric'
            
        Returns:
            VaR value (positive number representing potential loss)
        """
        try:
            if returns.empty:
                return 0.0
            
            if method == 'historical':
                var = np.percentile(returns.dropna(), confidence_level * 100)
            elif method == 'parametric':
                mean = returns.mean()
                std = returns.std()
                var = stats.norm.ppf(confidence_level, mean, std)
            else:
                raise ValueError("Method must be 'historical' or 'parametric'")
            
            # Return as positive number (potential loss)
            return abs(var) if not np.isnan(var) else 0.0
            
        except Exception as e:
            self.logger.error(f"Failed to calculate VaR: {str(e)}")
            return 0.0
    
    def calculate_cvar(self, returns: pd.Series, confidence_level: float = 0.05) -> float:
        """
        Calculate Conditional Value at Risk (CVaR/Expected Shortfall).
        
        Args:
            returns: Series of returns
            confidence_level: Confidence level
            
        Returns:
            CVaR value
        """
        try:
            if returns.empty:
                return 0.0
            
            var = self.calculate_var(returns, confidence_level, 'historical')
            # Get returns worse than VaR
            tail_returns = returns[returns <= -var]
            
            if tail_returns.empty:
                return var
            
            cvar = abs(tail_returns.mean())
            return cvar if not np.isnan(cvar) else 0.0
            
        except Exception as e:
            self.logger.error(f"Failed to calculate CVaR: {str(e)}")
            return 0.0
    
    def calculate_max_drawdown(self, prices: pd.Series) -> Dict[str, float]:
        """
        Calculate maximum drawdown and related metrics.
        
        Args:
            prices: Series of prices
            
        Returns:
            Dictionary with drawdown metrics
        """
        try:
            if prices.empty:
                return {'max_drawdown': 0.0, 'drawdown_duration': 0, 'current_drawdown': 0.0}
            
            # Calculate running maximum
            running_max = prices.expanding().max()
            
            # Calculate drawdown
            drawdown = (prices - running_max) / running_max
            
            # Maximum drawdown
            max_drawdown = abs(drawdown.min())
            
            # Current drawdown
            current_drawdown = abs(drawdown.iloc[-1])
            
            # Drawdown duration (simplified - days since peak)
            drawdown_duration = 0
            for i in range(len(drawdown) - 1, -1, -1):
                if drawdown.iloc[i] < -0.001:  # More than 0.1% drawdown
                    drawdown_duration += 1
                else:
                    break
            
            return {
                'max_drawdown': max_drawdown,
                'drawdown_duration': drawdown_duration,
                'current_drawdown': current_drawdown
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate max drawdown: {str(e)}")
            return {'max_drawdown': 0.0, 'drawdown_duration': 0, 'current_drawdown': 0.0}
    
    def calculate_sharpe_ratio(self, returns: pd.Series, 
                             risk_free_rate: float = 0.06) -> float:
        """
        Calculate Sharpe ratio.
        
        Args:
            returns: Series of returns
            risk_free_rate: Risk-free rate (annualized)
            
        Returns:
            Sharpe ratio
        """
        try:
            if returns.empty:
                return 0.0
            
            # Convert risk-free rate to daily
            daily_rf = (1 + risk_free_rate) ** (1/252) - 1
            
            # Calculate excess returns
            excess_returns = returns - daily_rf
            
            # Calculate Sharpe ratio
            if excess_returns.std() == 0:
                return 0.0
            
            sharpe = excess_returns.mean() / excess_returns.std() * np.sqrt(252)
            
            return sharpe if not np.isnan(sharpe) else 0.0
            
        except Exception as e:
            self.logger.error(f"Failed to calculate Sharpe ratio: {str(e)}")
            return 0.0
    
    def calculate_beta(self, asset_returns: pd.Series, 
                      market_returns: pd.Series) -> float:
        """
        Calculate beta relative to market.
        
        Args:
            asset_returns: Returns of the asset
            market_returns: Returns of the market benchmark
            
        Returns:
            Beta value
        """
        try:
            if asset_returns.empty or market_returns.empty:
                return 1.0
            
            # Align the series
            aligned_data = pd.DataFrame({
                'asset': asset_returns,
                'market': market_returns
            }).dropna()
            
            if len(aligned_data) < 10:  # Need minimum data points
                return 1.0
            
            # Calculate beta using covariance
            covariance = aligned_data['asset'].cov(aligned_data['market'])
            market_variance = aligned_data['market'].var()
            
            if market_variance == 0:
                return 1.0
            
            beta = covariance / market_variance
            
            return beta if not np.isnan(beta) else 1.0
            
        except Exception as e:
            self.logger.error(f"Failed to calculate beta: {str(e)}")
            return 1.0
    
    def calculate_correlation_matrix(self, returns_data: pd.DataFrame,
                                   method: str = 'pearson') -> pd.DataFrame:
        """
        Calculate correlation matrix for multiple assets.
        
        Args:
            returns_data: DataFrame with returns for multiple assets
            method: Correlation method ('pearson', 'spearman', 'kendall')
            
        Returns:
            Correlation matrix
        """
        try:
            if returns_data.empty:
                return pd.DataFrame()
            
            correlation_matrix = returns_data.corr(method=method)
            
            return correlation_matrix
            
        except Exception as e:
            self.logger.error(f"Failed to calculate correlation matrix: {str(e)}")
            return pd.DataFrame()
    
    def calculate_portfolio_risk(self, returns_data: pd.DataFrame,
                               weights: List[float]) -> Dict[str, float]:
        """
        Calculate portfolio risk metrics.
        
        Args:
            returns_data: DataFrame with returns for portfolio components
            weights: Portfolio weights
            
        Returns:
            Dictionary with portfolio risk metrics
        """
        try:
            if returns_data.empty or len(weights) != len(returns_data.columns):
                return {'portfolio_volatility': 0.0, 'portfolio_var': 0.0}
            
            # Ensure weights sum to 1
            weights = np.array(weights)
            weights = weights / weights.sum()
            
            # Calculate portfolio returns
            portfolio_returns = (returns_data * weights).sum(axis=1)
            
            # Calculate metrics
            portfolio_vol = self.calculate_volatility(portfolio_returns)
            portfolio_var = self.calculate_var(portfolio_returns)
            portfolio_sharpe = self.calculate_sharpe_ratio(portfolio_returns)
            
            return {
                'portfolio_volatility': portfolio_vol,
                'portfolio_var': portfolio_var,
                'portfolio_sharpe': portfolio_sharpe,
                'portfolio_returns_std': portfolio_returns.std(),
                'portfolio_returns_mean': portfolio_returns.mean()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate portfolio risk: {str(e)}")
            return {'portfolio_volatility': 0.0, 'portfolio_var': 0.0}
    
    def calculate_risk_adjusted_returns(self, returns: pd.Series,
                                      benchmark_returns: pd.Series = None) -> Dict[str, float]:
        """
        Calculate various risk-adjusted return metrics.
        
        Args:
            returns: Asset returns
            benchmark_returns: Benchmark returns (optional)
            
        Returns:
            Dictionary with risk-adjusted metrics
        """
        try:
            if returns.empty:
                return {}
            
            metrics = {}
            
            # Basic metrics
            metrics['sharpe_ratio'] = self.calculate_sharpe_ratio(returns)
            metrics['volatility'] = self.calculate_volatility(returns)
            metrics['var_95'] = self.calculate_var(returns, 0.05)
            
            # Calmar ratio (annual return / max drawdown)
            if len(returns) > 252:
                annual_return = (1 + returns.mean()) ** 252 - 1
                prices = (1 + returns).cumprod()
                max_dd = self.calculate_max_drawdown(prices)['max_drawdown']
                
                if max_dd > 0:
                    metrics['calmar_ratio'] = annual_return / max_dd
                else:
                    metrics['calmar_ratio'] = 0.0
            
            # Sortino ratio (downside deviation)
            downside_returns = returns[returns < 0]
            if not downside_returns.empty:
                downside_std = downside_returns.std() * np.sqrt(252)
                if downside_std > 0:
                    annual_return = returns.mean() * 252
                    metrics['sortino_ratio'] = annual_return / downside_std
                else:
                    metrics['sortino_ratio'] = 0.0
            
            # Information ratio (if benchmark provided)
            if benchmark_returns is not None and not benchmark_returns.empty:
                aligned_data = pd.DataFrame({
                    'asset': returns,
                    'benchmark': benchmark_returns
                }).dropna()
                
                if not aligned_data.empty:
                    excess_returns = aligned_data['asset'] - aligned_data['benchmark']
                    if excess_returns.std() > 0:
                        metrics['information_ratio'] = (excess_returns.mean() / excess_returns.std()) * np.sqrt(252)
                    else:
                        metrics['information_ratio'] = 0.0
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to calculate risk-adjusted returns: {str(e)}")
            return {}
    
    def calculate_tail_risk_measures(self, returns: pd.Series) -> Dict[str, float]:
        """
        Calculate tail risk measures.
        
        Args:
            returns: Series of returns
            
        Returns:
            Dictionary with tail risk metrics
        """
        try:
            if returns.empty:
                return {}
            
            metrics = {}
            
            # Skewness and Kurtosis
            metrics['skewness'] = returns.skew()
            metrics['kurtosis'] = returns.kurtosis()
            
            # Multiple VaR levels
            for confidence in [0.01, 0.05, 0.10]:
                metrics[f'var_{int((1-confidence)*100)}'] = self.calculate_var(returns, confidence)
                metrics[f'cvar_{int((1-confidence)*100)}'] = self.calculate_cvar(returns, confidence)
            
            # Tail ratio (average of top 5% / average of bottom 5%)
            sorted_returns = returns.sort_values()
            n = len(sorted_returns)
            tail_size = max(1, int(n * 0.05))
            
            bottom_tail = sorted_returns.head(tail_size).mean()
            top_tail = sorted_returns.tail(tail_size).mean()
            
            if bottom_tail != 0:
                metrics['tail_ratio'] = abs(top_tail / bottom_tail)
            else:
                metrics['tail_ratio'] = 0.0
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to calculate tail risk measures: {str(e)}")
            return {}
    
    def calculate_regime_risk(self, returns: pd.Series, 
                            window: int = 63) -> Dict[str, float]:
        """
        Calculate regime-based risk measures.
        
        Args:
            returns: Series of returns
            window: Rolling window for regime detection
            
        Returns:
            Dictionary with regime risk metrics
        """
        try:
            if returns.empty or len(returns) < window * 2:
                return {}
            
            # Calculate rolling volatility
            rolling_vol = returns.rolling(window=window).std() * np.sqrt(252)
            
            # Define regimes based on volatility
            vol_median = rolling_vol.median()
            high_vol_threshold = vol_median * 1.5
            low_vol_threshold = vol_median * 0.7
            
            # Classify regimes
            regimes = pd.Series(index=rolling_vol.index, dtype=str)
            regimes[rolling_vol >= high_vol_threshold] = 'High Volatility'
            regimes[rolling_vol <= low_vol_threshold] = 'Low Volatility'
            regimes[regimes.isna()] = 'Normal Volatility'
            
            # Calculate regime statistics
            regime_stats = {}
            for regime in regimes.unique():
                if pd.isna(regime):
                    continue
                regime_returns = returns[regimes == regime]
                if not regime_returns.empty:
                    regime_stats[regime] = {
                        'frequency': len(regime_returns) / len(returns),
                        'avg_return': regime_returns.mean() * 252,
                        'volatility': regime_returns.std() * np.sqrt(252),
                        'sharpe': self.calculate_sharpe_ratio(regime_returns)
                    }
            
            # Current regime
            current_regime = regimes.iloc[-1] if not regimes.empty else 'Unknown'
            
            return {
                'current_regime': current_regime,
                'regime_stats': regime_stats,
                'regime_volatility': rolling_vol.iloc[-1] if not rolling_vol.empty else 0.0
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate regime risk: {str(e)}")
            return {}