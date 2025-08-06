"""
Bond Data Collector

Collects bond data from Indian fixed income markets including government securities and corporate bonds.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pandas as pd
import yfinance as yf
from .base_collector import BaseDataCollector


class BondDataCollector(BaseDataCollector):
    """
    Collector for Indian bond market data.
    
    Covers:
    - Government Securities (G-Sec)
    - State Development Loans (SDL)
    - Corporate Bonds
    - Treasury Bills
    - Yield Curves
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__(config_path)
        
        # Bond symbol mappings (using US Treasury as proxy for demonstration)
        self.bond_mapping = {
            # Government Securities (using US Treasury as proxy)
            '10Y_GSEC': '^TNX',      # 10-Year Treasury Yield
            '5Y_GSEC': '^FVX',       # 5-Year Treasury Yield
            '2Y_GSEC': '^IRX',       # 2-Year Treasury Yield (proxy)
            '30Y_GSEC': '^TYX',      # 30-Year Treasury Yield
            
            # Corporate Bond Indices (using US as proxy)
            'AAA_CORP': 'LQD',       # Investment Grade Corp Bonds ETF
            'AA_CORP': 'VCIT',       # Intermediate Corp Bonds ETF
            'HIGH_YIELD': 'HYG',     # High Yield Corp Bonds ETF
        }
        
        # RBI data endpoints (hypothetical - would need actual RBI API)
        self.rbi_endpoints = {
            'yield_curve': '/yield_curve',
            'gsec_prices': '/gsec_prices',
            'policy_rates': '/policy_rates'
        }
    
    def fetch_data(self, symbols: List[str], start_date: datetime, 
                   end_date: datetime, **kwargs) -> pd.DataFrame:
        """
        Fetch bond data for given symbols and date range.
        
        Args:
            symbols: List of bond symbols
            start_date: Start date
            end_date: End date
            **kwargs: Additional parameters
            
        Returns:
            DataFrame with bond yield/price data
        """
        start_date, end_date = self._validate_date_range(start_date, end_date)
        source = kwargs.get('source', 'yahoo')
        
        all_data = []
        
        for symbol in symbols:
            try:
                if source == 'yahoo':
                    data = self._fetch_yahoo_bond_data(symbol, start_date, end_date)
                elif source == 'rbi':
                    data = self._fetch_rbi_data(symbol, start_date, end_date)
                else:
                    data = self._fetch_yahoo_bond_data(symbol, start_date, end_date)
                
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
    
    def _fetch_yahoo_bond_data(self, symbol: str, start_date: datetime, 
                              end_date: datetime) -> pd.DataFrame:
        """Fetch bond data from Yahoo Finance."""
        yahoo_symbol = self.bond_mapping.get(symbol, symbol)
        
        try:
            ticker = yf.Ticker(yahoo_symbol)
            data = ticker.history(
                start=start_date.strftime('%Y-%m-%d'),
                end=end_date.strftime('%Y-%m-%d'),
                interval='1d'
            )
            
            # For yield symbols, the close price is the yield
            if symbol.endswith('_GSEC') or symbol == 'POLICY_RATE':
                data = data.rename(columns={
                    'Close': 'yield',
                    'Open': 'yield_open',
                    'High': 'yield_high',
                    'Low': 'yield_low'
                })
            else:
                # For bond ETFs, keep price data
                data = data.rename(columns={
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low',
                    'Close': 'close',
                    'Volume': 'volume'
                })
            
            data['date'] = data.index
            data = data.reset_index(drop=True)
            
            return data
            
        except Exception as e:
            self.logger.error(f"Yahoo Finance error for bond {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_rbi_data(self, symbol: str, start_date: datetime, 
                       end_date: datetime) -> pd.DataFrame:
        """Fetch bond data from RBI (Reserve Bank of India) APIs."""
        # This is a placeholder implementation
        # In practice, you would need to implement actual RBI API calls
        try:
            # Simulate RBI data structure
            if symbol.endswith('_GSEC'):
                # Generate sample yield data
                dates = pd.date_range(start_date, end_date, freq='D')
                base_yield = 6.5 if '10Y' in symbol else 5.8
                
                yields = base_yield + (pd.Series(range(len(dates))) * 0.001)  # Slight trend
                
                data = pd.DataFrame({
                    'date': dates,
                    'yield': yields,
                    'yield_open': yields - 0.01,
                    'yield_high': yields + 0.02,
                    'yield_low': yields - 0.02
                })
                
                return data
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"RBI API error for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def get_available_symbols(self) -> List[str]:
        """Get list of available bond symbols."""
        return list(self.bond_mapping.keys()) + [
            'POLICY_RATE', '91D_TBILL', '182D_TBILL', '364D_TBILL'
        ]
    
    def get_yield_curve(self, date: Optional[datetime] = None) -> pd.DataFrame:
        """
        Get yield curve data for a specific date.
        
        Args:
            date: Date for yield curve (default: latest)
            
        Returns:
            DataFrame with yield curve data
        """
        if date is None:
            date = datetime.now()
            
        tenors = ['91D_TBILL', '182D_TBILL', '364D_TBILL', '2Y_GSEC', '5Y_GSEC', '10Y_GSEC', '30Y_GSEC']
        maturity_years = [0.25, 0.5, 1, 2, 5, 10, 30]
        
        yield_data = []
        
        for i, tenor in enumerate(tenors):
            try:
                # Get latest yield data
                end_date = date
                start_date = date - timedelta(days=5)
                
                data = self.fetch_data([tenor], start_date, end_date)
                if not data.empty:
                    latest_yield = data.iloc[-1].get('yield', data.iloc[-1].get('close', 0))
                    yield_data.append({
                        'tenor': tenor,
                        'maturity_years': maturity_years[i],
                        'yield': latest_yield,
                        'date': date
                    })
            except Exception as e:
                self.logger.error(f"Failed to get yield for {tenor}: {str(e)}")
                continue
        
        return pd.DataFrame(yield_data)
    
    def get_policy_rates(self) -> Dict[str, float]:
        """Get current monetary policy rates."""
        # This would typically fetch from RBI API
        # For now, return typical Indian policy rates
        return {
            'repo_rate': 6.50,
            'reverse_repo_rate': 3.35,
            'bank_rate': 6.75,
            'crr': 4.50,  # Cash Reserve Ratio
            'slr': 18.00,  # Statutory Liquidity Ratio
            'msf_rate': 6.75  # Marginal Standing Facility
        }
    
    def calculate_duration_risk(self, symbols: List[str] = None) -> pd.DataFrame:
        """
        Calculate duration risk for government securities.
        
        Args:
            symbols: List of bond symbols (default: all G-Sec)
            
        Returns:
            DataFrame with duration metrics
        """
        if symbols is None:
            symbols = ['2Y_GSEC', '5Y_GSEC', '10Y_GSEC', '30Y_GSEC']
        
        duration_data = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        for symbol in symbols:
            try:
                data = self.fetch_data([symbol], start_date, end_date)
                if not data.empty and len(data) > 1:
                    # Calculate yield volatility (proxy for duration risk)
                    yields = data['yield'] if 'yield' in data.columns else data['close']
                    yield_volatility = yields.std()
                    avg_yield = yields.mean()
                    
                    # Approximate modified duration (simplified calculation)
                    maturity = float(symbol.split('Y')[0]) if 'Y' in symbol else 1
                    approx_duration = maturity / (1 + avg_yield/100)
                    
                    duration_data.append({
                        'symbol': symbol,
                        'avg_yield': avg_yield,
                        'yield_volatility': yield_volatility,
                        'approx_duration': approx_duration,
                        'duration_risk_score': yield_volatility * approx_duration
                    })
                    
            except Exception as e:
                self.logger.error(f"Failed to calculate duration risk for {symbol}: {str(e)}")
                continue
        
        return pd.DataFrame(duration_data)
    
    def get_credit_spreads(self) -> pd.DataFrame:
        """Calculate credit spreads over government securities."""
        try:
            # Get government benchmark yield (10Y G-Sec)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5)
            
            govt_data = self.fetch_data(['10Y_GSEC'], start_date, end_date)
            corp_data = self.fetch_data(['AAA_CORP', 'AA_CORP'], start_date, end_date)
            
            if govt_data.empty or corp_data.empty:
                return pd.DataFrame()
            
            govt_yield = govt_data.iloc[-1].get('yield', govt_data.iloc[-1].get('close', 0))
            
            spreads_data = []
            for symbol in ['AAA_CORP', 'AA_CORP']:
                corp_subset = corp_data[corp_data['Symbol'] == symbol]
                if not corp_subset.empty:
                    corp_yield = corp_subset.iloc[-1].get('yield', corp_subset.iloc[-1].get('close', 0))
                    spread = corp_yield - govt_yield
                    
                    spreads_data.append({
                        'bond_type': symbol,
                        'corporate_yield': corp_yield,
                        'government_yield': govt_yield,
                        'credit_spread': spread,
                        'date': end_date
                    })
            
            return pd.DataFrame(spreads_data)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate credit spreads: {str(e)}")
            return pd.DataFrame()
    
    def analyze_yield_curve_shape(self) -> Dict[str, Any]:
        """Analyze the shape of the yield curve."""
        try:
            yield_curve = self.get_yield_curve()
            
            if yield_curve.empty:
                return {}
            
            # Sort by maturity
            yield_curve = yield_curve.sort_values('maturity_years')
            
            # Calculate curve characteristics
            short_yield = yield_curve.iloc[0]['yield']  # Shortest maturity
            long_yield = yield_curve.iloc[-1]['yield']   # Longest maturity
            
            slope = long_yield - short_yield
            
            # Determine curve shape
            if slope > 0.5:
                shape = "Steep"
            elif slope > 0:
                shape = "Normal"
            elif slope > -0.5:
                shape = "Flat"
            else:
                shape = "Inverted"
            
            # Calculate curvature (2Y, 10Y, 30Y)
            if len(yield_curve) >= 3:
                two_year = yield_curve[yield_curve['maturity_years'] == 2]['yield'].iloc[0] if 2 in yield_curve['maturity_years'].values else None
                ten_year = yield_curve[yield_curve['maturity_years'] == 10]['yield'].iloc[0] if 10 in yield_curve['maturity_years'].values else None
                thirty_year = yield_curve[yield_curve['maturity_years'] == 30]['yield'].iloc[0] if 30 in yield_curve['maturity_years'].values else None
                
                if all(x is not None for x in [two_year, ten_year, thirty_year]):
                    curvature = thirty_year + two_year - 2 * ten_year
                else:
                    curvature = None
            else:
                curvature = None
            
            return {
                'shape': shape,
                'slope': slope,
                'curvature': curvature,
                'short_rate': short_yield,
                'long_rate': long_yield,
                'analysis_date': datetime.now()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to analyze yield curve shape: {str(e)}")
            return {}