"""
Data Aggregator

Aggregates data from multiple collectors and provides unified access to market data.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pandas as pd

from .equity_collector import EquityDataCollector
from .bond_collector import BondDataCollector
from .commodity_collector import CommodityDataCollector
from .economic_collector import EconomicDataCollector


class DataAggregator:
    """
    Aggregates data from multiple data collectors to provide unified market data access.
    
    This class serves as a central hub for accessing all types of market data
    required by the multi-asset indicator.
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the Data Aggregator.
        
        Args:
            config_path: Path to configuration file
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Initialize all data collectors
        self.equity_collector = EquityDataCollector(config_path)
        self.bond_collector = BondDataCollector(config_path)
        self.commodity_collector = CommodityDataCollector(config_path)
        self.economic_collector = EconomicDataCollector(config_path)
        
        # Cache for storing aggregated data
        self._cache = {}
        self._cache_timestamps = {}
        self._cache_ttl = 300  # 5 minutes cache TTL
    
    def _is_cache_valid(self, key: str) -> bool:
        """Check if cached data is still valid."""
        if key not in self._cache_timestamps:
            return False
        
        cache_time = self._cache_timestamps[key]
        return (datetime.now() - cache_time).total_seconds() < self._cache_ttl
    
    def _update_cache(self, key: str, data: Any):
        """Update cache with new data."""
        self._cache[key] = data
        self._cache_timestamps[key] = datetime.now()
    
    def get_market_overview(self) -> Dict[str, Any]:
        """
        Get comprehensive market overview across all asset classes.
        
        Returns:
            Dictionary with market overview data
        """
        cache_key = 'market_overview'
        
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]
        
        try:
            overview = {
                'timestamp': datetime.now().isoformat(),
                'equity_markets': {},
                'bond_markets': {},
                'commodity_markets': {},
                'economic_indicators': {}
            }
            
            # Equity markets overview
            try:
                indices = self.equity_collector.get_market_indices()
                sector_performance = self.equity_collector.get_sector_performance()
                trending_stocks = self.equity_collector.get_trending_stocks()
                
                overview['equity_markets'] = {
                    'major_indices': indices.to_dict('records') if not indices.empty else [],
                    'sector_performance': sector_performance.to_dict('records') if not sector_performance.empty else [],
                    'trending_stocks': trending_stocks.to_dict('records') if not trending_stocks.empty else []
                }
            except Exception as e:
                self.logger.error(f"Failed to get equity overview: {str(e)}")
                overview['equity_markets'] = {'error': str(e)}
            
            # Bond markets overview
            try:
                yield_curve = self.bond_collector.get_yield_curve()
                policy_rates = self.bond_collector.get_policy_rates()
                credit_spreads = self.bond_collector.get_credit_spreads()
                
                overview['bond_markets'] = {
                    'yield_curve': yield_curve.to_dict('records') if not yield_curve.empty else [],
                    'policy_rates': policy_rates,
                    'credit_spreads': credit_spreads.to_dict('records') if not credit_spreads.empty else []
                }
            except Exception as e:
                self.logger.error(f"Failed to get bond overview: {str(e)}")
                overview['bond_markets'] = {'error': str(e)}
            
            # Commodity markets overview
            try:
                commodity_performance = self.commodity_collector.get_commodity_performance()
                mcx_data = self.commodity_collector.get_mcx_live_data()
                gold_silver_ratio = self.commodity_collector.get_gold_silver_ratio()
                
                overview['commodity_markets'] = {
                    'performance': commodity_performance.to_dict('records') if not commodity_performance.empty else [],
                    'mcx_live': mcx_data.to_dict('records') if not mcx_data.empty else [],
                    'gold_silver_ratio': gold_silver_ratio
                }
            except Exception as e:
                self.logger.error(f"Failed to get commodity overview: {str(e)}")
                overview['commodity_markets'] = {'error': str(e)}
            
            # Economic indicators overview
            try:
                economic_momentum = self.economic_collector.calculate_economic_momentum()
                inflation_data = self.economic_collector.get_inflation_dashboard()
                monetary_policy = self.economic_collector.get_monetary_policy_summary()
                leading_indicators = self.economic_collector.get_leading_indicators()
                
                overview['economic_indicators'] = {
                    'economic_momentum': economic_momentum,
                    'inflation': inflation_data,
                    'monetary_policy': monetary_policy,
                    'leading_indicators': leading_indicators
                }
            except Exception as e:
                self.logger.error(f"Failed to get economic overview: {str(e)}")
                overview['economic_indicators'] = {'error': str(e)}
            
            self._update_cache(cache_key, overview)
            return overview
            
        except Exception as e:
            self.logger.error(f"Failed to get market overview: {str(e)}")
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    def get_correlation_analysis(self, lookback_days: int = 252) -> Dict[str, Any]:
        """
        Get correlation analysis across asset classes.
        
        Args:
            lookback_days: Number of days for correlation calculation
            
        Returns:
            Dictionary with correlation data
        """
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)
            
            # Collect price data for major assets
            assets_data = {}
            
            # Equity indices
            equity_symbols = ['NIFTY50', 'SENSEX', 'NIFTYBANK']
            equity_data = self.equity_collector.fetch_data(equity_symbols, start_date, end_date)
            
            for symbol in equity_symbols:
                symbol_data = equity_data[equity_data['Symbol'] == symbol]
                if not symbol_data.empty:
                    assets_data[symbol] = symbol_data.set_index('date')['close']
            
            # Commodities
            commodity_symbols = ['GOLD', 'SILVER', 'CRUDEOIL']
            commodity_data = self.commodity_collector.fetch_data(commodity_symbols, start_date, end_date)
            
            for symbol in commodity_symbols:
                symbol_data = commodity_data[commodity_data['Symbol'] == symbol]
                if not symbol_data.empty:
                    assets_data[symbol] = symbol_data.set_index('date')['close']
            
            # Bonds (using proxy yields)
            bond_symbols = ['10Y_GSEC', '5Y_GSEC']
            bond_data = self.bond_collector.fetch_data(bond_symbols, start_date, end_date)
            
            for symbol in bond_symbols:
                symbol_data = bond_data[bond_data['Symbol'] == symbol]
                if not symbol_data.empty:
                    yield_col = 'yield' if 'yield' in symbol_data.columns else 'close'
                    assets_data[symbol] = symbol_data.set_index('date')[yield_col]
            
            if assets_data:
                # Create combined DataFrame
                combined_df = pd.DataFrame(assets_data)
                
                # Calculate returns
                returns_df = combined_df.pct_change().dropna()
                
                # Calculate correlation matrix
                correlation_matrix = returns_df.corr()
                
                # Calculate volatilities
                volatilities = returns_df.std() * (252 ** 0.5)  # Annualized
                
                return {
                    'correlation_matrix': correlation_matrix.to_dict(),
                    'volatilities': volatilities.to_dict(),
                    'assets_analyzed': list(assets_data.keys()),
                    'period_days': lookback_days,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                return {'error': 'No data available for correlation analysis'}
                
        except Exception as e:
            self.logger.error(f"Failed to calculate correlations: {str(e)}")
            return {'error': str(e)}
    
    def get_risk_metrics_summary(self, lookback_days: int = 252) -> Dict[str, Any]:
        """
        Get risk metrics summary across asset classes.
        
        Args:
            lookback_days: Number of days for risk calculation
            
        Returns:
            Dictionary with risk metrics
        """
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)
            
            risk_summary = {
                'equity_risks': {},
                'bond_risks': {},
                'commodity_risks': {},
                'overall_market_risk': {},
                'timestamp': datetime.now().isoformat()
            }
            
            # Equity risk metrics
            try:
                nifty_data = self.equity_collector.fetch_data(['NIFTY50'], start_date, end_date)
                if not nifty_data.empty:
                    returns = nifty_data['close'].pct_change().dropna()
                    
                    risk_summary['equity_risks'] = {
                        'volatility': returns.std() * (252 ** 0.5) * 100,  # Annualized %
                        'var_95': abs(returns.quantile(0.05)) * 100,
                        'max_daily_loss': abs(returns.min()) * 100,
                        'max_daily_gain': returns.max() * 100
                    }
            except Exception as e:
                risk_summary['equity_risks'] = {'error': str(e)}
            
            # Bond risk metrics
            try:
                bond_data = self.bond_collector.fetch_data(['10Y_GSEC'], start_date, end_date)
                if not bond_data.empty:
                    yield_col = 'yield' if 'yield' in bond_data.columns else 'close'
                    yield_changes = bond_data[yield_col].diff().dropna()
                    
                    risk_summary['bond_risks'] = {
                        'yield_volatility': yield_changes.std() * 100,  # basis points
                        'max_yield_increase': yield_changes.max() * 100,
                        'max_yield_decrease': abs(yield_changes.min()) * 100
                    }
            except Exception as e:
                risk_summary['bond_risks'] = {'error': str(e)}
            
            # Commodity risk metrics
            try:
                gold_data = self.commodity_collector.fetch_data(['GOLD'], start_date, end_date)
                if not gold_data.empty:
                    returns = gold_data['close'].pct_change().dropna()
                    
                    risk_summary['commodity_risks'] = {
                        'gold_volatility': returns.std() * (252 ** 0.5) * 100,
                        'gold_var_95': abs(returns.quantile(0.05)) * 100
                    }
            except Exception as e:
                risk_summary['commodity_risks'] = {'error': str(e)}
            
            # Overall market risk assessment
            try:
                # Simple risk score based on volatility levels
                equity_vol = risk_summary['equity_risks'].get('volatility', 20)
                
                if equity_vol > 30:
                    risk_level = 'High'
                elif equity_vol > 20:
                    risk_level = 'Medium'
                else:
                    risk_level = 'Low'
                
                risk_summary['overall_market_risk'] = {
                    'risk_level': risk_level,
                    'primary_risk_factor': 'Equity Volatility',
                    'risk_score': min(100, equity_vol * 2)  # Simple scoring
                }
            except Exception as e:
                risk_summary['overall_market_risk'] = {'error': str(e)}
            
            return risk_summary
            
        except Exception as e:
            self.logger.error(f"Failed to calculate risk metrics: {str(e)}")
            return {'error': str(e)}
    
    def get_sector_rotation_signals(self) -> Dict[str, Any]:
        """
        Get sector rotation signals based on relative performance.
        
        Returns:
            Dictionary with sector rotation analysis
        """
        try:
            sector_performance = self.equity_collector.get_sector_performance()
            
            if sector_performance.empty:
                return {'error': 'No sector performance data available'}
            
            # Sort by performance
            sector_performance = sector_performance.sort_values('change_percent', ascending=False)
            
            # Identify rotation signals
            top_performers = sector_performance.head(3)
            bottom_performers = sector_performance.tail(3)
            
            # Simple rotation signal logic
            rotation_signals = []
            
            # Strong outperformers
            for _, sector in top_performers.iterrows():
                if sector['change_percent'] > 2:
                    rotation_signals.append({
                        'sector': sector['sector'],
                        'signal': 'Strong Outperformer',
                        'performance': sector['change_percent'],
                        'action': 'Consider Overweight'
                    })
            
            # Underperformers
            for _, sector in bottom_performers.iterrows():
                if sector['change_percent'] < -2:
                    rotation_signals.append({
                        'sector': sector['sector'],
                        'signal': 'Underperformer',
                        'performance': sector['change_percent'],
                        'action': 'Consider Underweight'
                    })
            
            return {
                'rotation_signals': rotation_signals,
                'sector_performance': sector_performance.to_dict('records'),
                'analysis_date': datetime.now().strftime('%Y-%m-%d'),
                'top_sector': top_performers.iloc[0]['sector'] if not top_performers.empty else None,
                'worst_sector': bottom_performers.iloc[-1]['sector'] if not bottom_performers.empty else None
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get sector rotation signals: {str(e)}")
            return {'error': str(e)}
    
    def get_data_quality_report(self) -> Dict[str, Any]:
        """
        Get data quality report across all collectors.
        
        Returns:
            Dictionary with data quality metrics
        """
        try:
            report = {
                'timestamp': datetime.now().isoformat(),
                'collectors_status': {},
                'overall_quality': 'Good'  # Default
            }
            
            # Test each collector
            collectors = {
                'equity': self.equity_collector,
                'bond': self.bond_collector,
                'commodity': self.commodity_collector,
                'economic': self.economic_collector
            }
            
            issues_count = 0
            
            for name, collector in collectors.items():
                try:
                    # Test basic functionality
                    symbols = collector.get_available_symbols()
                    
                    status = {
                        'available_symbols': len(symbols),
                        'status': 'Active',
                        'last_test': datetime.now().isoformat()
                    }
                    
                    # Additional tests based on collector type
                    if name == 'equity':
                        trending = collector.get_trending_stocks()
                        status['trending_stocks_available'] = not trending.empty
                    elif name == 'commodity':
                        performance = collector.get_commodity_performance()
                        status['performance_data_available'] = not performance.empty
                    elif name == 'economic':
                        momentum = collector.calculate_economic_momentum()
                        status['economic_data_available'] = bool(momentum)
                    
                    report['collectors_status'][name] = status
                    
                except Exception as e:
                    report['collectors_status'][name] = {
                        'status': 'Error',
                        'error': str(e),
                        'last_test': datetime.now().isoformat()
                    }
                    issues_count += 1
            
            # Determine overall quality
            if issues_count == 0:
                report['overall_quality'] = 'Excellent'
            elif issues_count <= 1:
                report['overall_quality'] = 'Good'
            elif issues_count <= 2:
                report['overall_quality'] = 'Fair'
            else:
                report['overall_quality'] = 'Poor'
            
            report['issues_count'] = issues_count
            report['total_collectors'] = len(collectors)
            
            return report
            
        except Exception as e:
            self.logger.error(f"Failed to generate data quality report: {str(e)}")
            return {'error': str(e)}
    
    def clear_cache(self):
        """Clear all cached data."""
        self._cache.clear()
        self._cache_timestamps.clear()
        self.logger.info("Data aggregator cache cleared")