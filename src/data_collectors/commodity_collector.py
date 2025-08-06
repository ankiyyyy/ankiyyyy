"""
Commodity Data Collector

Collects commodity futures data from Indian commodity exchanges (MCX) and international sources.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pandas as pd
import yfinance as yf
from .base_collector import BaseDataCollector


class CommodityDataCollector(BaseDataCollector):
    """
    Collector for Indian commodity market data from MCX and international sources.
    
    Covers:
    - Precious metals (Gold, Silver)
    - Base metals (Copper, Aluminium, Zinc, Lead, Nickel)
    - Energy (Crude oil, Natural gas)
    - Agricultural commodities (Wheat, Rice, Sugar, Cotton)
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__(config_path)
        self.api_base_url = self.config.get('data_sources', {}).get('commodities', {}).get('api_url', 'https://indianapi.in')
        
        # Commodity symbol mappings
        self.commodity_mapping = {
            # Precious Metals
            'GOLD': 'GC=F',           # Gold futures
            'SILVER': 'SI=F',         # Silver futures
            'GOLDM': 'GOLDM',         # MCX Gold Mini
            'SILVERM': 'SILVERM',     # MCX Silver Mini
            
            # Base Metals
            'COPPER': 'HG=F',         # Copper futures
            'ALUMINIUM': 'ALUMINIUM', # MCX Aluminium
            'ZINC': 'ZINC',           # MCX Zinc
            'LEAD': 'LEAD',           # MCX Lead
            'NICKEL': 'NICKEL',       # MCX Nickel
            
            # Energy
            'CRUDEOIL': 'CL=F',       # WTI Crude Oil
            'NATURALGAS': 'NG=F',     # Natural Gas
            'MENTHAOIL': 'MENTHAOIL', # MCX Mentha Oil
            
            # Agricultural
            'WHEAT': 'ZW=F',          # Wheat futures
            'RICE': 'RICE',           # MCX Rice
            'SUGAR': 'SB=F',          # Sugar futures
            'COTTON': 'CT=F',         # Cotton futures
            'CARDAMOM': 'CARDAMOM',   # MCX Cardamom
            'TURMERIC': 'TURMERIC',   # MCX Turmeric
            'CORIANDER': 'CORIANDER', # MCX Coriander
        }
        
        # MCX specific commodities (Indian domestic)
        self.mcx_commodities = [
            'GOLDM', 'SILVERM', 'ALUMINIUM', 'ZINC', 'LEAD', 'NICKEL',
            'MENTHAOIL', 'RICE', 'CARDAMOM', 'TURMERIC', 'CORIANDER'
        ]
    
    def fetch_data(self, symbols: List[str], start_date: datetime, 
                   end_date: datetime, **kwargs) -> pd.DataFrame:
        """
        Fetch commodity data for given symbols and date range.
        
        Args:
            symbols: List of commodity symbols
            start_date: Start date
            end_date: End date
            **kwargs: Additional parameters
            
        Returns:
            DataFrame with commodity price data
        """
        start_date, end_date = self._validate_date_range(start_date, end_date)
        source = kwargs.get('source', 'mixed')  # Use mixed sources
        
        all_data = []
        
        for symbol in symbols:
            try:
                if symbol in self.mcx_commodities:
                    # Use Indian API for MCX commodities
                    data = self._fetch_mcx_data(symbol, start_date, end_date)
                else:
                    # Use Yahoo Finance for international commodities
                    data = self._fetch_yahoo_commodity_data(symbol, start_date, end_date)
                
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
    
    def _fetch_yahoo_commodity_data(self, symbol: str, start_date: datetime, 
                                   end_date: datetime) -> pd.DataFrame:
        """Fetch commodity data from Yahoo Finance."""
        yahoo_symbol = self.commodity_mapping.get(symbol, symbol)
        
        try:
            ticker = yf.Ticker(yahoo_symbol)
            data = ticker.history(
                start=start_date.strftime('%Y-%m-%d'),
                end=end_date.strftime('%Y-%m-%d'),
                interval='1d'
            )
            
            # Standardize column names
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
            self.logger.error(f"Yahoo Finance error for commodity {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_mcx_data(self, symbol: str, start_date: datetime, 
                       end_date: datetime) -> pd.DataFrame:
        """Fetch MCX commodity data from Indian API."""
        try:
            url = f"{self.api_base_url}/commodities"
            response = self._make_request(url)
            data = response.json()
            
            # Find the specific commodity
            commodity_data = None
            for item in data:
                if item.get('commoditySymbol', '').upper() == symbol.upper():
                    commodity_data = item
                    break
            
            if commodity_data:
                # Convert to DataFrame format
                current_data = {
                    'date': [pd.to_datetime(commodity_data.get('dataTimestamp', datetime.now()))],
                    'open': [float(commodity_data.get('openingPrice', 0))],
                    'high': [float(commodity_data.get('highPrice', 0))],
                    'low': [float(commodity_data.get('lowPrice', 0))],
                    'close': [float(commodity_data.get('lastTradedPrice', 0))],
                    'volume': [int(commodity_data.get('totalVolume', 0))]
                }
                
                df = pd.DataFrame(current_data)
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"MCX API error for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def get_available_symbols(self) -> List[str]:
        """Get list of available commodity symbols."""
        return list(self.commodity_mapping.keys())
    
    def get_mcx_live_data(self) -> pd.DataFrame:
        """Get live MCX commodity data."""
        try:
            url = f"{self.api_base_url}/commodities"
            response = self._make_request(url)
            data = response.json()
            
            commodities_data = []
            for item in data:
                commodities_data.append({
                    'symbol': item.get('commoditySymbol', ''),
                    'last_price': float(item.get('lastTradedPrice', 0)),
                    'open_price': float(item.get('openingPrice', 0)),
                    'high_price': float(item.get('highPrice', 0)),
                    'low_price': float(item.get('lowPrice', 0)),
                    'close_price': float(item.get('closingPrice', 0)),
                    'volume': int(item.get('totalVolume', 0)),
                    'change': float(item.get('priceChange', 0)),
                    'change_percent': float(item.get('percentageChange', 0)),
                    'expiry_date': item.get('expiryDate', ''),
                    'contract_size': int(item.get('contractSize', 0)),
                    'price_unit': item.get('priceUnit', ''),
                    'timestamp': pd.to_datetime(item.get('dataTimestamp', datetime.now()))
                })
            
            return pd.DataFrame(commodities_data)
            
        except Exception as e:
            self.logger.error(f"Failed to get MCX live data: {str(e)}")
            return pd.DataFrame()
    
    def get_commodity_performance(self) -> pd.DataFrame:
        """Get commodity performance summary."""
        commodities = ['GOLD', 'SILVER', 'COPPER', 'CRUDEOIL', 'NATURALGAS']
        
        performance_data = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)  # 30-day performance
        
        for commodity in commodities:
            try:
                data = self._fetch_yahoo_commodity_data(commodity, start_date, end_date)
                if not data.empty and len(data) > 1:
                    latest_price = data.iloc[-1]['close']
                    start_price = data.iloc[0]['close']
                    
                    # Calculate performance metrics
                    total_return = ((latest_price - start_price) / start_price) * 100
                    volatility = data['close'].pct_change().std() * (252 ** 0.5) * 100  # Annualized volatility
                    
                    performance_data.append({
                        'commodity': commodity,
                        'current_price': latest_price,
                        'start_price': start_price,
                        'total_return_30d': total_return,
                        'volatility_annualized': volatility,
                        'high_30d': data['high'].max(),
                        'low_30d': data['low'].min()
                    })
                    
            except Exception as e:
                self.logger.error(f"Failed to get performance for {commodity}: {str(e)}")
                continue
        
        return pd.DataFrame(performance_data)
    
    def get_gold_silver_ratio(self) -> float:
        """Calculate Gold-Silver ratio."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=2)
            
            gold_data = self._fetch_yahoo_commodity_data('GOLD', start_date, end_date)
            silver_data = self._fetch_yahoo_commodity_data('SILVER', start_date, end_date)
            
            if not gold_data.empty and not silver_data.empty:
                gold_price = gold_data.iloc[-1]['close']
                silver_price = silver_data.iloc[-1]['close']
                
                return gold_price / silver_price
            else:
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to calculate Gold-Silver ratio: {str(e)}")
            return None
    
    def get_commodity_correlations(self, days: int = 252) -> pd.DataFrame:
        """
        Calculate correlations between major commodities.
        
        Args:
            days: Number of days for correlation calculation
            
        Returns:
            Correlation matrix DataFrame
        """
        major_commodities = ['GOLD', 'SILVER', 'COPPER', 'CRUDEOIL', 'NATURALGAS']
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        price_data = {}
        
        for commodity in major_commodities:
            try:
                data = self._fetch_yahoo_commodity_data(commodity, start_date, end_date)
                if not data.empty:
                    price_data[commodity] = data.set_index('date')['close']
            except Exception as e:
                self.logger.error(f"Failed to get data for correlation: {commodity}: {str(e)}")
                continue
        
        if price_data:
            df = pd.DataFrame(price_data)
            # Calculate daily returns
            returns = df.pct_change().dropna()
            # Calculate correlation matrix
            correlation_matrix = returns.corr()
            return correlation_matrix
        else:
            return pd.DataFrame()
    
    def get_seasonal_patterns(self, symbol: str, years: int = 5) -> pd.DataFrame:
        """
        Analyze seasonal patterns for a commodity.
        
        Args:
            symbol: Commodity symbol
            years: Number of years to analyze
            
        Returns:
            DataFrame with seasonal analysis
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=years * 365)
        
        try:
            data = self.fetch_data([symbol], start_date, end_date)
            
            if data.empty:
                return pd.DataFrame()
            
            # Add time-based features
            data['date'] = pd.to_datetime(data['date'])
            data['month'] = data['date'].dt.month
            data['quarter'] = data['date'].dt.quarter
            data['year'] = data['date'].dt.year
            
            # Calculate monthly returns
            data['monthly_return'] = data.groupby(['year', 'month'])['close'].pct_change()
            
            # Seasonal analysis
            seasonal_stats = data.groupby('month').agg({
                'close': ['mean', 'std'],
                'monthly_return': ['mean', 'std', 'count']
            }).round(4)
            
            seasonal_stats.columns = ['avg_price', 'price_std', 'avg_return', 'return_std', 'observations']
            seasonal_stats['month'] = seasonal_stats.index
            
            return seasonal_stats.reset_index(drop=True)
            
        except Exception as e:
            self.logger.error(f"Failed to analyze seasonal patterns for {symbol}: {str(e)}")
            return pd.DataFrame()