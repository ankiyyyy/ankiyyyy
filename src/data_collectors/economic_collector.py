"""
Economic Data Collector

Collects macroeconomic data relevant to Indian markets including inflation, GDP, 
monetary policy indicators, and other economic metrics.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
from .base_collector import BaseDataCollector


class EconomicDataCollector(BaseDataCollector):
    """
    Collector for Indian macroeconomic data.
    
    Covers:
    - Inflation (CPI, WPI, Core CPI)
    - GDP and Industrial Production
    - Monetary Policy indicators
    - Currency and forex reserves
    - Trade balance and current account
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__(config_path)
        
        # Economic indicator mappings
        self.economic_indicators = {
            'CPI_INFLATION': 'Consumer Price Index',
            'WPI_INFLATION': 'Wholesale Price Index', 
            'CORE_CPI': 'Core CPI (ex-food, fuel)',
            'GDP_GROWTH': 'GDP Growth Rate',
            'IIP_GROWTH': 'Index of Industrial Production',
            'REPO_RATE': 'RBI Repo Rate',
            'CRR': 'Cash Reserve Ratio',
            'SLR': 'Statutory Liquidity Ratio',
            'FOREX_RESERVES': 'Foreign Exchange Reserves',
            'USDINR': 'USD/INR Exchange Rate',
            'TRADE_BALANCE': 'Trade Balance',
            'CURRENT_ACCOUNT': 'Current Account Balance',
            'FII_FLOWS': 'Foreign Institutional Investment Flows',
            'DII_FLOWS': 'Domestic Institutional Investment Flows'
        }
        
        # Sample historical data (in practice, would fetch from government APIs)
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize sample economic data for demonstration."""
        # This would typically be fetched from RBI, MOSPI, and other government sources
        self.sample_data = {
            'CPI_INFLATION': {'current': 5.69, 'trend': 'stable'},
            'WPI_INFLATION': {'current': 1.84, 'trend': 'declining'},
            'CORE_CPI': {'current': 4.98, 'trend': 'stable'},
            'GDP_GROWTH': {'current': 7.6, 'trend': 'growing'},
            'IIP_GROWTH': {'current': 5.2, 'trend': 'volatile'},
            'REPO_RATE': {'current': 6.50, 'trend': 'stable'},
            'CRR': {'current': 4.50, 'trend': 'stable'},
            'SLR': {'current': 18.00, 'trend': 'stable'},
            'FOREX_RESERVES': {'current': 645.0, 'trend': 'growing'},  # USD Billion
            'USDINR': {'current': 83.25, 'trend': 'weakening'},
            'TRADE_BALANCE': {'current': -20.5, 'trend': 'deficit'},  # USD Billion
            'CURRENT_ACCOUNT': {'current': -1.2, 'trend': 'deficit'},  # % of GDP
            'FII_FLOWS': {'current': 2.5, 'trend': 'positive'},  # USD Billion (monthly)
            'DII_FLOWS': {'current': 3.8, 'trend': 'positive'}   # USD Billion (monthly)
        }
    
    def fetch_data(self, symbols: List[str], start_date: datetime, 
                   end_date: datetime, **kwargs) -> pd.DataFrame:
        """
        Fetch economic data for given indicators and date range.
        
        Args:
            symbols: List of economic indicators
            start_date: Start date
            end_date: End date
            **kwargs: Additional parameters
            
        Returns:
            DataFrame with economic indicator data
        """
        start_date, end_date = self._validate_date_range(start_date, end_date)
        
        all_data = []
        
        for symbol in symbols:
            try:
                data = self._generate_economic_series(symbol, start_date, end_date)
                if not data.empty:
                    data['Symbol'] = symbol
                    all_data.append(data)
                    
            except Exception as e:
                self.logger.error(f"Failed to fetch data for {symbol}: {str(e)}")
                continue
        
        if all_data:
            result = pd.concat(all_data, ignore_index=True)
            return self._clean_dataframe(result)
        else:
            return pd.DataFrame()
    
    def _generate_economic_series(self, indicator: str, start_date: datetime, 
                                 end_date: datetime) -> pd.DataFrame:
        """Generate time series for economic indicator."""
        try:
            # Generate monthly data points
            dates = pd.date_range(start_date, end_date, freq='M')
            
            if indicator not in self.sample_data:
                return pd.DataFrame()
            
            base_value = self.sample_data[indicator]['current']
            trend = self.sample_data[indicator]['trend']
            
            # Generate synthetic time series based on trend
            values = []
            for i, date in enumerate(dates):
                if trend == 'growing':
                    value = base_value * (1 + 0.001 * i) + np.random.normal(0, base_value * 0.02)
                elif trend == 'declining':
                    value = base_value * (1 - 0.001 * i) + np.random.normal(0, base_value * 0.02)
                elif trend == 'volatile':
                    value = base_value + np.random.normal(0, base_value * 0.05)
                else:  # stable
                    value = base_value + np.random.normal(0, base_value * 0.01)
                
                values.append(max(0, value))  # Ensure non-negative values
            
            data = pd.DataFrame({
                'date': dates,
                'value': values,
                'indicator': indicator
            })
            
            return data
            
        except Exception as e:
            self.logger.error(f"Failed to generate series for {indicator}: {str(e)}")
            return pd.DataFrame()
    
    def get_available_symbols(self) -> List[str]:
        """Get list of available economic indicators."""
        return list(self.economic_indicators.keys())
    
    def get_inflation_dashboard(self) -> Dict[str, Any]:
        """Get comprehensive inflation dashboard."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)  # 1 year of data
            
            inflation_indicators = ['CPI_INFLATION', 'WPI_INFLATION', 'CORE_CPI']
            data = self.fetch_data(inflation_indicators, start_date, end_date)
            
            dashboard = {}
            
            for indicator in inflation_indicators:
                indicator_data = data[data['Symbol'] == indicator]
                if not indicator_data.empty:
                    current_value = indicator_data.iloc[-1]['value']
                    previous_value = indicator_data.iloc[-2]['value'] if len(indicator_data) > 1 else current_value
                    
                    # Calculate year-over-year change
                    if len(indicator_data) >= 12:
                        yoy_change = current_value - indicator_data.iloc[-12]['value']
                    else:
                        yoy_change = 0
                    
                    dashboard[indicator] = {
                        'current': round(current_value, 2),
                        'previous': round(previous_value, 2),
                        'change': round(current_value - previous_value, 2),
                        'yoy_change': round(yoy_change, 2),
                        'description': self.economic_indicators[indicator]
                    }
            
            # Add RBI target information
            dashboard['RBI_TARGET'] = {
                'target': 4.0,
                'tolerance_band': '±2%',
                'current_deviation': round(dashboard.get('CPI_INFLATION', {}).get('current', 0) - 4.0, 2)
            }
            
            return dashboard
            
        except Exception as e:
            self.logger.error(f"Failed to create inflation dashboard: {str(e)}")
            return {}
    
    def get_monetary_policy_summary(self) -> Dict[str, Any]:
        """Get monetary policy summary."""
        try:
            policy_indicators = ['REPO_RATE', 'CRR', 'SLR']
            
            summary = {}
            for indicator in policy_indicators:
                if indicator in self.sample_data:
                    summary[indicator] = {
                        'current': self.sample_data[indicator]['current'],
                        'description': self.economic_indicators[indicator],
                        'trend': self.sample_data[indicator]['trend']
                    }
            
            # Add policy stance assessment
            current_repo = summary.get('REPO_RATE', {}).get('current', 6.5)
            if current_repo >= 6.5:
                policy_stance = 'Neutral to Restrictive'
            elif current_repo >= 5.5:
                policy_stance = 'Neutral'
            else:
                policy_stance = 'Accommodative'
            
            summary['POLICY_STANCE'] = policy_stance
            summary['LAST_UPDATED'] = datetime.now().strftime('%Y-%m-%d')
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to create monetary policy summary: {str(e)}")
            return {}
    
    def get_growth_indicators(self) -> Dict[str, Any]:
        """Get economic growth indicators."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            
            growth_indicators = ['GDP_GROWTH', 'IIP_GROWTH']
            data = self.fetch_data(growth_indicators, start_date, end_date)
            
            growth_summary = {}
            
            for indicator in growth_indicators:
                indicator_data = data[data['Symbol'] == indicator]
                if not indicator_data.empty:
                    recent_values = indicator_data.tail(4)['value'].tolist()  # Last 4 quarters/months
                    avg_growth = np.mean(recent_values)
                    growth_trend = 'Improving' if recent_values[-1] > recent_values[0] else 'Weakening'
                    
                    growth_summary[indicator] = {
                        'current': round(recent_values[-1], 2),
                        'average_4q': round(avg_growth, 2),
                        'trend': growth_trend,
                        'description': self.economic_indicators[indicator]
                    }
            
            return growth_summary
            
        except Exception as e:
            self.logger.error(f"Failed to create growth indicators: {str(e)}")
            return {}
    
    def get_external_sector_data(self) -> Dict[str, Any]:
        """Get external sector indicators."""
        try:
            external_indicators = ['FOREX_RESERVES', 'USDINR', 'TRADE_BALANCE', 'CURRENT_ACCOUNT', 'FII_FLOWS']
            
            external_data = {}
            for indicator in external_indicators:
                if indicator in self.sample_data:
                    external_data[indicator] = {
                        'current': self.sample_data[indicator]['current'],
                        'trend': self.sample_data[indicator]['trend'],
                        'description': self.economic_indicators[indicator]
                    }
            
            # Calculate import cover (months of imports covered by reserves)
            if 'FOREX_RESERVES' in external_data and 'TRADE_BALANCE' in external_data:
                reserves = external_data['FOREX_RESERVES']['current']
                # Assume monthly imports of ~50 billion USD (approximate)
                monthly_imports = 50.0
                import_cover = reserves / monthly_imports
                external_data['IMPORT_COVER_MONTHS'] = round(import_cover, 1)
            
            return external_data
            
        except Exception as e:
            self.logger.error(f"Failed to get external sector data: {str(e)}")
            return {}
    
    def calculate_economic_momentum(self) -> Dict[str, Any]:
        """Calculate overall economic momentum score."""
        try:
            # Get key indicators
            inflation = self.get_inflation_dashboard()
            growth = self.get_growth_indicators()
            external = self.get_external_sector_data()
            
            # Calculate momentum scores (0-100 scale)
            scores = {}
            
            # Growth momentum (40% weight)
            gdp_growth = growth.get('GDP_GROWTH', {}).get('current', 0)
            growth_score = min(100, max(0, gdp_growth * 10))  # Scale GDP growth
            scores['growth'] = growth_score
            
            # Inflation stability (30% weight)
            cpi_inflation = inflation.get('CPI_INFLATION', {}).get('current', 0)
            inflation_deviation = abs(cpi_inflation - 4.0)  # Deviation from RBI target
            inflation_score = max(0, 100 - inflation_deviation * 20)
            scores['inflation'] = inflation_score
            
            # External stability (20% weight)
            usdinr_trend = external.get('USDINR', {}).get('trend', 'stable')
            fii_flows = external.get('FII_FLOWS', {}).get('current', 0)
            
            external_score = 50  # Base score
            if usdinr_trend == 'stable':
                external_score += 20
            elif usdinr_trend == 'strengthening':
                external_score += 30
            else:  # weakening
                external_score -= 10
                
            if fii_flows > 0:
                external_score += 20
            
            external_score = min(100, max(0, external_score))
            scores['external'] = external_score
            
            # Monetary policy (10% weight)
            policy_summary = self.get_monetary_policy_summary()
            policy_stance = policy_summary.get('POLICY_STANCE', 'Neutral')
            
            if policy_stance == 'Accommodative':
                policy_score = 80
            elif policy_stance == 'Neutral':
                policy_score = 60
            else:  # Restrictive
                policy_score = 40
                
            scores['policy'] = policy_score
            
            # Calculate weighted overall score
            overall_score = (
                scores['growth'] * 0.4 +
                scores['inflation'] * 0.3 +
                scores['external'] * 0.2 +
                scores['policy'] * 0.1
            )
            
            # Determine momentum category
            if overall_score >= 75:
                momentum_category = 'Strong Positive'
            elif overall_score >= 60:
                momentum_category = 'Moderate Positive'
            elif overall_score >= 40:
                momentum_category = 'Neutral'
            elif overall_score >= 25:
                momentum_category = 'Moderate Negative'
            else:
                momentum_category = 'Weak'
            
            return {
                'overall_score': round(overall_score, 1),
                'category': momentum_category,
                'component_scores': scores,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate economic momentum: {str(e)}")
            return {'overall_score': 50, 'category': 'Neutral', 'component_scores': {}}
    
    def get_leading_indicators(self) -> Dict[str, Any]:
        """Get leading economic indicators."""
        try:
            # These would typically be more sophisticated leading indicators
            # For now, using available data as proxies
            
            leading_indicators = {
                'PMI_MANUFACTURING': {'value': 56.5, 'signal': 'Expansion'},  # >50 = expansion
                'PMI_SERVICES': {'value': 58.2, 'signal': 'Strong Expansion'},
                'CREDIT_GROWTH': {'value': 15.8, 'signal': 'Healthy'},  # YoY % growth
                'CAPACITY_UTILIZATION': {'value': 74.5, 'signal': 'Improving'},
                'BUSINESS_CONFIDENCE': {'value': 62.3, 'signal': 'Optimistic'}
            }
            
            # Calculate composite leading index
            values = [ind['value'] for ind in leading_indicators.values()]
            composite_index = np.mean(values)
            
            if composite_index >= 60:
                outlook = 'Positive'
            elif composite_index >= 50:
                outlook = 'Neutral to Positive'
            elif composite_index >= 40:
                outlook = 'Neutral'
            else:
                outlook = 'Cautious'
            
            return {
                'indicators': leading_indicators,
                'composite_index': round(composite_index, 1),
                'outlook': outlook,
                'last_updated': datetime.now().strftime('%Y-%m-%d')
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get leading indicators: {str(e)}")
            return {}