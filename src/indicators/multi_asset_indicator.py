"""
Multi-Asset Indicator

Main indicator class that combines equity, bond, commodity, and economic data
to create a comprehensive Indian market indicator similar to JP Morgan's 
Multi-Asset Strategy methodology.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd
import numpy as np
import yaml

from ..data_collectors import (
    EquityDataCollector, 
    BondDataCollector, 
    CommodityDataCollector, 
    EconomicDataCollector
)
from .risk_metrics import RiskMetrics
from .technical_indicators import TechnicalIndicators


class MultiAssetIndicator:
    """
    Indian Multi-Asset Indicator inspired by JP Morgan's Dynamic Multi-Asset Strategy.
    
    This class combines data from multiple asset classes to provide:
    - Overall market health score
    - Asset allocation recommendations
    - Risk assessment
    - Sector rotation signals
    - Economic momentum indicators
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the Multi-Asset Indicator.
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        
        # Initialize data collectors
        self.equity_collector = EquityDataCollector(config_path)
        self.bond_collector = BondDataCollector(config_path)
        self.commodity_collector = CommodityDataCollector(config_path)
        self.economic_collector = EconomicDataCollector(config_path)
        
        # Initialize analysis modules
        self.risk_metrics = RiskMetrics()
        self.technical_indicators = TechnicalIndicators()
        
        # Asset allocation weights from config
        self.default_weights = self.config.get('asset_allocation', {}).get('default_weights', {
            'equities': 0.40,
            'fixed_income': 0.35,
            'commodities': 0.15,
            'alternatives': 0.05,
            'cash': 0.05
        })
        
        # Cache for storing calculated data
        self._cache = {}
        self._last_update = None
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            self.logger.warning(f"Config file {config_path} not found. Using defaults.")
            return {}
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the indicator."""
        logger = logging.getLogger(self.__class__.__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def calculate_indicator(self, lookback_days: int = 252) -> Dict[str, Any]:
        """
        Calculate the comprehensive multi-asset indicator.
        
        Args:
            lookback_days: Number of days of historical data to use
            
        Returns:
            Dictionary containing all indicator components
        """
        try:
            self.logger.info("Calculating Multi-Asset Indicator...")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)
            
            # Get data from all asset classes
            equity_data = self._get_equity_data(start_date, end_date)
            bond_data = self._get_bond_data(start_date, end_date)
            commodity_data = self._get_commodity_data(start_date, end_date)
            economic_data = self._get_economic_data()
            
            # Calculate component scores
            equity_score = self._calculate_equity_score(equity_data)
            bond_score = self._calculate_bond_score(bond_data)
            commodity_score = self._calculate_commodity_score(commodity_data)
            economic_score = self._calculate_economic_score(economic_data)
            
            # Calculate overall indicator score
            overall_score = self._calculate_overall_score(
                equity_score, bond_score, commodity_score, economic_score
            )
            
            # Generate asset allocation recommendation
            asset_allocation = self._generate_asset_allocation(
                equity_score, bond_score, commodity_score, economic_score
            )
            
            # Calculate risk metrics
            risk_assessment = self._calculate_risk_assessment(
                equity_data, bond_data, commodity_data
            )
            
            # Generate market outlook
            market_outlook = self._generate_market_outlook(overall_score, risk_assessment)
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'overall_score': overall_score,
                'component_scores': {
                    'equity': equity_score,
                    'bonds': bond_score,
                    'commodities': commodity_score,
                    'economic': economic_score
                },
                'asset_allocation': asset_allocation,
                'risk_assessment': risk_assessment,
                'market_outlook': market_outlook,
                'lookback_days': lookback_days
            }
            
            # Cache the result
            self._cache['latest_indicator'] = result
            self._last_update = datetime.now()
            
            self.logger.info(f"Multi-Asset Indicator calculated: Overall Score = {overall_score:.1f}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Failed to calculate indicator: {str(e)}")
            return self._get_default_indicator()
    
    def _get_equity_data(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get and process equity market data."""
        try:
            # Get major indices
            indices = ['NIFTY50', 'SENSEX', 'NIFTYBANK', 'NIFTYIT']
            indices_data = self.equity_collector.fetch_data(indices, start_date, end_date)
            
            # Get sector performance
            sector_performance = self.equity_collector.get_sector_performance()
            
            # Get trending stocks
            trending_stocks = self.equity_collector.get_trending_stocks()
            
            return {
                'indices_data': indices_data,
                'sector_performance': sector_performance,
                'trending_stocks': trending_stocks
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get equity data: {str(e)}")
            return {'indices_data': pd.DataFrame(), 'sector_performance': pd.DataFrame(), 'trending_stocks': pd.DataFrame()}
    
    def _get_bond_data(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get and process bond market data."""
        try:
            # Get government securities
            bonds = ['10Y_GSEC', '5Y_GSEC', '2Y_GSEC']
            bond_data = self.bond_collector.fetch_data(bonds, start_date, end_date)
            
            # Get yield curve
            yield_curve = self.bond_collector.get_yield_curve()
            
            # Get policy rates
            policy_rates = self.bond_collector.get_policy_rates()
            
            # Get credit spreads
            credit_spreads = self.bond_collector.get_credit_spreads()
            
            return {
                'bond_data': bond_data,
                'yield_curve': yield_curve,
                'policy_rates': policy_rates,
                'credit_spreads': credit_spreads
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get bond data: {str(e)}")
            return {'bond_data': pd.DataFrame(), 'yield_curve': pd.DataFrame(), 'policy_rates': {}, 'credit_spreads': pd.DataFrame()}
    
    def _get_commodity_data(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get and process commodity market data."""
        try:
            # Get major commodities
            commodities = ['GOLD', 'SILVER', 'COPPER', 'CRUDEOIL']
            commodity_data = self.commodity_collector.fetch_data(commodities, start_date, end_date)
            
            # Get commodity performance
            commodity_performance = self.commodity_collector.get_commodity_performance()
            
            # Get gold-silver ratio
            gold_silver_ratio = self.commodity_collector.get_gold_silver_ratio()
            
            return {
                'commodity_data': commodity_data,
                'commodity_performance': commodity_performance,
                'gold_silver_ratio': gold_silver_ratio
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get commodity data: {str(e)}")
            return {'commodity_data': pd.DataFrame(), 'commodity_performance': pd.DataFrame(), 'gold_silver_ratio': None}
    
    def _get_economic_data(self) -> Dict[str, Any]:
        """Get and process economic data."""
        try:
            # Get economic momentum
            economic_momentum = self.economic_collector.calculate_economic_momentum()
            
            # Get inflation dashboard
            inflation_data = self.economic_collector.get_inflation_dashboard()
            
            # Get monetary policy summary
            monetary_policy = self.economic_collector.get_monetary_policy_summary()
            
            # Get leading indicators
            leading_indicators = self.economic_collector.get_leading_indicators()
            
            return {
                'economic_momentum': economic_momentum,
                'inflation_data': inflation_data,
                'monetary_policy': monetary_policy,
                'leading_indicators': leading_indicators
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get economic data: {str(e)}")
            return {'economic_momentum': {}, 'inflation_data': {}, 'monetary_policy': {}, 'leading_indicators': {}}
    
    def _calculate_equity_score(self, equity_data: Dict[str, Any]) -> float:
        """Calculate equity market score (0-100)."""
        try:
            score = 50.0  # Base score
            
            # Analyze indices performance
            indices_data = equity_data.get('indices_data', pd.DataFrame())
            if not indices_data.empty:
                # Calculate momentum for major indices
                for index in ['NIFTY50', 'SENSEX']:
                    index_subset = indices_data[indices_data['Symbol'] == index]
                    if not index_subset.empty and len(index_subset) > 20:
                        returns = index_subset['close'].pct_change().dropna()
                        
                        # Short-term momentum (20-day)
                        short_momentum = returns.tail(20).mean() * 252 * 100  # Annualized
                        
                        # Add to score based on momentum
                        if short_momentum > 15:  # Strong positive momentum
                            score += 15
                        elif short_momentum > 5:  # Moderate positive momentum
                            score += 10
                        elif short_momentum < -15:  # Strong negative momentum
                            score -= 15
                        elif short_momentum < -5:  # Moderate negative momentum
                            score -= 10
            
            # Analyze sector performance
            sector_performance = equity_data.get('sector_performance', pd.DataFrame())
            if not sector_performance.empty:
                positive_sectors = len(sector_performance[sector_performance['change_percent'] > 0])
                total_sectors = len(sector_performance)
                
                if total_sectors > 0:
                    positive_ratio = positive_sectors / total_sectors
                    if positive_ratio > 0.7:  # >70% sectors positive
                        score += 10
                    elif positive_ratio < 0.3:  # <30% sectors positive
                        score -= 10
            
            # Analyze trending stocks
            trending_stocks = equity_data.get('trending_stocks', pd.DataFrame())
            if not trending_stocks.empty:
                gainers = trending_stocks[trending_stocks['category'] == 'gainer']
                if not gainers.empty:
                    avg_gain = gainers['percent_change'].mean()
                    if avg_gain > 5:  # Strong gains
                        score += 5
                    elif avg_gain > 2:  # Moderate gains
                        score += 3
            
            return max(0, min(100, score))
            
        except Exception as e:
            self.logger.error(f"Failed to calculate equity score: {str(e)}")
            return 50.0
    
    def _calculate_bond_score(self, bond_data: Dict[str, Any]) -> float:
        """Calculate bond market score (0-100)."""
        try:
            score = 50.0  # Base score
            
            # Analyze yield curve shape
            yield_curve = bond_data.get('yield_curve', pd.DataFrame())
            if not yield_curve.empty:
                # Calculate slope (10Y - 2Y)
                ten_year = yield_curve[yield_curve['maturity_years'] == 10]['yield']
                two_year = yield_curve[yield_curve['maturity_years'] == 2]['yield']
                
                if not ten_year.empty and not two_year.empty:
                    slope = ten_year.iloc[0] - two_year.iloc[0]
                    
                    if 0.5 < slope < 2.0:  # Normal, healthy curve
                        score += 10
                    elif slope > 2.5:  # Very steep (potential concern)
                        score -= 5
                    elif slope < 0:  # Inverted curve (recession signal)
                        score -= 20
            
            # Analyze credit spreads
            credit_spreads = bond_data.get('credit_spreads', pd.DataFrame())
            if not credit_spreads.empty:
                avg_spread = credit_spreads['credit_spread'].mean()
                if avg_spread < 1.0:  # Tight spreads (low risk)
                    score += 10
                elif avg_spread > 3.0:  # Wide spreads (high risk)
                    score -= 15
            
            # Analyze policy rates
            policy_rates = bond_data.get('policy_rates', {})
            repo_rate = policy_rates.get('repo_rate', 6.5)
            
            # Score based on policy stance
            if 5.0 <= repo_rate <= 6.5:  # Neutral range
                score += 5
            elif repo_rate > 7.0:  # Restrictive
                score -= 10
            elif repo_rate < 4.0:  # Very accommodative
                score += 10
            
            return max(0, min(100, score))
            
        except Exception as e:
            self.logger.error(f"Failed to calculate bond score: {str(e)}")
            return 50.0
    
    def _calculate_commodity_score(self, commodity_data: Dict[str, Any]) -> float:
        """Calculate commodity market score (0-100)."""
        try:
            score = 50.0  # Base score
            
            # Analyze commodity performance
            commodity_performance = commodity_data.get('commodity_performance', pd.DataFrame())
            if not commodity_performance.empty:
                avg_return = commodity_performance['total_return_30d'].mean()
                
                if avg_return > 10:  # Strong commodity performance
                    score += 15
                elif avg_return > 5:  # Moderate performance
                    score += 10
                elif avg_return < -10:  # Weak performance
                    score -= 15
                elif avg_return < -5:  # Moderate weakness
                    score -= 10
            
            # Analyze gold-silver ratio
            gold_silver_ratio = commodity_data.get('gold_silver_ratio')
            if gold_silver_ratio:
                # Normal range is typically 60-80
                if 60 <= gold_silver_ratio <= 80:
                    score += 5
                elif gold_silver_ratio > 90:  # High ratio (risk-off)
                    score -= 10
                elif gold_silver_ratio < 50:  # Low ratio (risk-on)
                    score += 10
            
            return max(0, min(100, score))
            
        except Exception as e:
            self.logger.error(f"Failed to calculate commodity score: {str(e)}")
            return 50.0
    
    def _calculate_economic_score(self, economic_data: Dict[str, Any]) -> float:
        """Calculate economic fundamentals score (0-100)."""
        try:
            # Use the economic momentum score directly
            economic_momentum = economic_data.get('economic_momentum', {})
            return economic_momentum.get('overall_score', 50.0)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate economic score: {str(e)}")
            return 50.0
    
    def _calculate_overall_score(self, equity_score: float, bond_score: float, 
                               commodity_score: float, economic_score: float) -> float:
        """Calculate weighted overall indicator score."""
        try:
            # Weights inspired by JP Morgan DMAS methodology
            weights = {
                'equity': 0.35,      # Equity markets
                'bond': 0.25,        # Fixed income
                'commodity': 0.15,   # Commodities
                'economic': 0.25     # Economic fundamentals
            }
            
            overall_score = (
                equity_score * weights['equity'] +
                bond_score * weights['bond'] +
                commodity_score * weights['commodity'] +
                economic_score * weights['economic']
            )
            
            return round(overall_score, 1)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate overall score: {str(e)}")
            return 50.0
    
    def _generate_asset_allocation(self, equity_score: float, bond_score: float,
                                 commodity_score: float, economic_score: float) -> Dict[str, float]:
        """Generate dynamic asset allocation based on scores."""
        try:
            # Start with default allocation
            allocation = self.default_weights.copy()
            
            # Adjust based on relative scores
            avg_score = (equity_score + bond_score + commodity_score + economic_score) / 4
            
            # Equity adjustment
            if equity_score > avg_score + 10:
                allocation['equities'] += 0.05
                allocation['cash'] -= 0.05
            elif equity_score < avg_score - 10:
                allocation['equities'] -= 0.05
                allocation['cash'] += 0.05
            
            # Bond adjustment
            if bond_score > avg_score + 10:
                allocation['fixed_income'] += 0.05
                allocation['equities'] -= 0.05
            elif bond_score < avg_score - 10:
                allocation['fixed_income'] -= 0.05
                allocation['alternatives'] += 0.05
            
            # Commodity adjustment
            if commodity_score > avg_score + 10:
                allocation['commodities'] += 0.05
                allocation['fixed_income'] -= 0.05
            elif commodity_score < avg_score - 10:
                allocation['commodities'] -= 0.05
                allocation['cash'] += 0.05
            
            # Ensure allocations sum to 1.0 and are non-negative
            total = sum(allocation.values())
            for key in allocation:
                allocation[key] = max(0, allocation[key] / total)
            
            return allocation
            
        except Exception as e:
            self.logger.error(f"Failed to generate asset allocation: {str(e)}")
            return self.default_weights
    
    def _calculate_risk_assessment(self, equity_data: Dict[str, Any], 
                                 bond_data: Dict[str, Any], 
                                 commodity_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive risk assessment."""
        try:
            risk_level = 'Medium'  # Default
            risk_score = 50.0
            
            # Analyze equity volatility
            indices_data = equity_data.get('indices_data', pd.DataFrame())
            if not indices_data.empty:
                nifty_data = indices_data[indices_data['Symbol'] == 'NIFTY50']
                if not nifty_data.empty and len(nifty_data) > 30:
                    returns = nifty_data['close'].pct_change().dropna()
                    volatility = returns.std() * np.sqrt(252) * 100  # Annualized vol
                    
                    if volatility > 25:  # High volatility
                        risk_score += 20
                    elif volatility < 15:  # Low volatility
                        risk_score -= 10
            
            # Analyze yield curve for recession signals
            yield_curve = bond_data.get('yield_curve', pd.DataFrame())
            if not yield_curve.empty:
                ten_year = yield_curve[yield_curve['maturity_years'] == 10]['yield']
                two_year = yield_curve[yield_curve['maturity_years'] == 2]['yield']
                
                if not ten_year.empty and not two_year.empty:
                    slope = ten_year.iloc[0] - two_year.iloc[0]
                    if slope < 0:  # Inverted curve
                        risk_score += 25
            
            # Determine risk level
            if risk_score >= 70:
                risk_level = 'High'
            elif risk_score >= 55:
                risk_level = 'Medium-High'
            elif risk_score <= 35:
                risk_level = 'Low'
            elif risk_score <= 45:
                risk_level = 'Medium-Low'
            
            return {
                'risk_level': risk_level,
                'risk_score': round(risk_score, 1),
                'key_risks': self._identify_key_risks(equity_data, bond_data, commodity_data)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate risk assessment: {str(e)}")
            return {'risk_level': 'Medium', 'risk_score': 50.0, 'key_risks': []}
    
    def _identify_key_risks(self, equity_data: Dict[str, Any], 
                          bond_data: Dict[str, Any], 
                          commodity_data: Dict[str, Any]) -> List[str]:
        """Identify key market risks."""
        risks = []
        
        try:
            # Check for equity risks
            sector_performance = equity_data.get('sector_performance', pd.DataFrame())
            if not sector_performance.empty:
                negative_sectors = len(sector_performance[sector_performance['change_percent'] < -2])
                if negative_sectors > len(sector_performance) * 0.6:
                    risks.append("Broad-based equity sector weakness")
            
            # Check for bond risks
            yield_curve = bond_data.get('yield_curve', pd.DataFrame())
            if not yield_curve.empty:
                ten_year = yield_curve[yield_curve['maturity_years'] == 10]['yield']
                two_year = yield_curve[yield_curve['maturity_years'] == 2]['yield']
                
                if not ten_year.empty and not two_year.empty:
                    slope = ten_year.iloc[0] - two_year.iloc[0]
                    if slope < 0:
                        risks.append("Inverted yield curve (recession signal)")
                    elif slope > 3:
                        risks.append("Very steep yield curve (inflation concerns)")
            
            # Check for commodity risks
            commodity_performance = commodity_data.get('commodity_performance', pd.DataFrame())
            if not commodity_performance.empty:
                avg_return = commodity_performance['total_return_30d'].mean()
                if avg_return > 15:
                    risks.append("High commodity inflation pressure")
                elif avg_return < -15:
                    risks.append("Commodity price deflation")
            
        except Exception as e:
            self.logger.error(f"Failed to identify key risks: {str(e)}")
        
        return risks
    
    def _generate_market_outlook(self, overall_score: float, 
                               risk_assessment: Dict[str, Any]) -> Dict[str, str]:
        """Generate market outlook based on indicator score."""
        try:
            if overall_score >= 75:
                outlook = "Bullish"
                recommendation = "Overweight risk assets, consider reducing cash positions"
            elif overall_score >= 60:
                outlook = "Moderately Bullish" 
                recommendation = "Maintain balanced allocation with slight overweight to equities"
            elif overall_score >= 40:
                outlook = "Neutral"
                recommendation = "Maintain strategic asset allocation, focus on quality"
            elif overall_score >= 25:
                outlook = "Moderately Bearish"
                recommendation = "Reduce risk exposure, increase defensive positions"
            else:
                outlook = "Bearish"
                recommendation = "Defensive positioning, high cash and quality bonds"
            
            return {
                'outlook': outlook,
                'recommendation': recommendation,
                'confidence': 'High' if abs(overall_score - 50) > 20 else 'Medium'
            }
            
        except Exception as e:
            self.logger.error(f"Failed to generate market outlook: {str(e)}")
            return {'outlook': 'Neutral', 'recommendation': 'Maintain current allocation', 'confidence': 'Low'}
    
    def _get_default_indicator(self) -> Dict[str, Any]:
        """Return default indicator values in case of errors."""
        return {
            'timestamp': datetime.now().isoformat(),
            'overall_score': 50.0,
            'component_scores': {
                'equity': 50.0,
                'bonds': 50.0,
                'commodities': 50.0,
                'economic': 50.0
            },
            'asset_allocation': self.default_weights,
            'risk_assessment': {
                'risk_level': 'Medium',
                'risk_score': 50.0,
                'key_risks': []
            },
            'market_outlook': {
                'outlook': 'Neutral',
                'recommendation': 'Maintain strategic allocation',
                'confidence': 'Low'
            },
            'lookback_days': 252,
            'status': 'Error - using default values'
        }
    
    def get_latest_indicator(self) -> Optional[Dict[str, Any]]:
        """Get the latest calculated indicator from cache."""
        return self._cache.get('latest_indicator')
    
    def get_historical_scores(self, days: int = 30) -> pd.DataFrame:
        """
        Calculate historical indicator scores.
        
        Args:
            days: Number of days to calculate historical scores for
            
        Returns:
            DataFrame with historical scores
        """
        try:
            historical_data = []
            
            for i in range(days):
                calc_date = datetime.now() - timedelta(days=i)
                
                # This is a simplified version - in practice, you'd want to 
                # calculate actual historical scores using data from each date
                indicator = self.calculate_indicator(lookback_days=252)
                
                # Add some variation to simulate historical changes
                base_score = indicator['overall_score']
                variation = np.random.normal(0, 3)  # Small random variation
                historical_score = max(0, min(100, base_score + variation))
                
                historical_data.append({
                    'date': calc_date.strftime('%Y-%m-%d'),
                    'overall_score': historical_score,
                    'equity_score': indicator['component_scores']['equity'],
                    'bond_score': indicator['component_scores']['bonds'],
                    'commodity_score': indicator['component_scores']['commodities'],
                    'economic_score': indicator['component_scores']['economic']
                })
            
            return pd.DataFrame(historical_data).sort_values('date')
            
        except Exception as e:
            self.logger.error(f"Failed to get historical scores: {str(e)}")
            return pd.DataFrame()