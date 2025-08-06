"""
Equity Data Collector

Collects equity data from Indian stock exchanges (NSE, BSE) using various APIs.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pandas as pd
import yfinance as yf
from nsepy import get_history
from .base_collector import BaseDataCollector


class EquityDataCollector(BaseDataCollector):
    """
    Collector for Indian equity market data from NSE and BSE.
    
    Supports multiple data sources:
    - NSEPy for historical NSE data
    - Yahoo Finance for real-time and historical data
    - Indian API for comprehensive market data
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__(config_path)
        self.api_base_url = self.config.get('data_sources', {}).get('indian_stocks', {}).get('api_base_url', 'https://indianapi.in')
        
        # Common Indian stock symbols mapping
        self.symbol_mapping = {
            # Nifty 50 major stocks
            'RELIANCE': 'RELIANCE.NS',
            'TCS': 'TCS.NS', 
            'HDFCBANK': 'HDFCBANK.NS',
            'INFY': 'INFY.NS',
            'HINDUNILVR': 'HINDUNILVR.NS',
            'ICICIBANK': 'ICICIBANK.NS',
            'HDFC': 'HDFC.NS',
            'KOTAKBANK': 'KOTAKBANK.NS',
            'BHARTIARTL': 'BHARTIARTL.NS',
            'ITC': 'ITC.NS',
            'SBIN': 'SBIN.NS',
            'BAJFINANCE': 'BAJFINANCE.NS',
            'LICI': 'LICI.NS',
            'ASIANPAINT': 'ASIANPAINT.NS',
            'MARUTI': 'MARUTI.NS',
            'TITAN': 'TITAN.NS',
            'ADANIENT': 'ADANIENT.NS',
            'ULTRACEMCO': 'ULTRACEMCO.NS',
            'AXISBANK': 'AXISBANK.NS',
            'NESTLEIND': 'NESTLEIND.NS',
            
            # Indices
            'NIFTY50': '^NSEI',
            'SENSEX': '^BSESN',
            'NIFTYBANK': '^NSEBANK',
            'NIFTYIT': '^CNXIT'
        }
    
    def fetch_data(self, symbols: List[str], start_date: datetime, 
                   end_date: datetime, **kwargs) -> pd.DataFrame:
        """
        Fetch equity data for given symbols and date range.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date
            end_date: End date
            **kwargs: Additional parameters (source, interval, etc.)
            
        Returns:
            DataFrame with OHLCV data
        """
        start_date, end_date = self._validate_date_range(start_date, end_date)
        source = kwargs.get('source', 'yahoo')  # Default to Yahoo Finance
        interval = kwargs.get('interval', '1d')
        
        all_data = []
        
        for symbol in symbols:
            try:
                if source == 'yahoo':
                    data = self._fetch_yahoo_data(symbol, start_date, end_date, interval)
                elif source == 'nsepy':
                    data = self._fetch_nsepy_data(symbol, start_date, end_date)
                elif source == 'indian_api':
                    data = self._fetch_indian_api_data(symbol, start_date, end_date)
                else:
                    self.logger.warning(f"Unknown source {source}, falling back to yahoo")
                    data = self._fetch_yahoo_data(symbol, start_date, end_date, interval)
                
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
    
    def _fetch_yahoo_data(self, symbol: str, start_date: datetime, 
                         end_date: datetime, interval: str = '1d') -> pd.DataFrame:
        """Fetch data from Yahoo Finance."""
        # Map symbol to Yahoo Finance format
        yahoo_symbol = self.symbol_mapping.get(symbol, f"{symbol}.NS")
        
        try:
            ticker = yf.Ticker(yahoo_symbol)
            data = ticker.history(
                start=start_date.strftime('%Y-%m-%d'),
                end=end_date.strftime('%Y-%m-%d'),
                interval=interval
            )
            
            if data.empty:
                # Try BSE format if NSE fails
                yahoo_symbol = f"{symbol}.BO"
                ticker = yf.Ticker(yahoo_symbol)
                data = ticker.history(
                    start=start_date.strftime('%Y-%m-%d'),
                    end=end_date.strftime('%Y-%m-%d'),
                    interval=interval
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
            self.logger.error(f"Yahoo Finance error for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_nsepy_data(self, symbol: str, start_date: datetime, 
                         end_date: datetime) -> pd.DataFrame:
        """Fetch data from NSEPy."""
        try:
            # Check if it's an index
            if symbol.upper() in ['NIFTY50', 'NIFTY', 'BANKNIFTY', 'NIFTYIT']:
                data = get_history(
                    symbol=symbol.upper(),
                    start=start_date,
                    end=end_date,
                    index=True
                )
            else:
                data = get_history(
                    symbol=symbol.upper(),
                    start=start_date,
                    end=end_date
                )
            
            # Standardize column names
            data = data.rename(columns={
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume',
                'Date': 'date'
            })
            
            if 'date' not in data.columns:
                data['date'] = data.index
                
            data = data.reset_index(drop=True)
            
            return data
            
        except Exception as e:
            self.logger.error(f"NSEPy error for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_indian_api_data(self, symbol: str, start_date: datetime, 
                              end_date: datetime) -> pd.DataFrame:
        """Fetch data from Indian API."""
        try:
            url = f"{self.api_base_url}/stock"
            params = {'name': symbol}
            
            response = self._make_request(url, params=params)
            data = response.json()
            
            # Extract relevant price data
            if 'currentPrice' in data:
                current_data = {
                    'date': [datetime.now().strftime('%Y-%m-%d')],
                    'open': [data.get('currentPrice', {}).get('NSE', 0)],
                    'high': [data.get('yearHigh', 0)],
                    'low': [data.get('yearLow', 0)],
                    'close': [data.get('currentPrice', {}).get('NSE', 0)],
                    'volume': [0]  # Volume not available in this endpoint
                }
                
                df = pd.DataFrame(current_data)
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Indian API error for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def get_available_symbols(self) -> List[str]:
        """Get list of available symbols."""
        # Return commonly traded Indian stocks
        return list(self.symbol_mapping.keys()) + [
            # Additional major stocks
            'WIPRO', 'TECHM', 'HCLTECH', 'POWERGRID', 'NTPC',
            'COALINDIA', 'ONGC', 'IOC', 'GRASIM', 'JSWSTEEL',
            'TATASTEEL', 'HINDALCO', 'ADANIPORTS', 'M&M',
            'BAJAJFINSV', 'HDFCLIFE', 'SBILIFE', 'DIVISLAB',
            'DRREDDY', 'SUNPHARMA', 'CIPLA', 'APOLLOHOSP',
            'BRITANNIA', 'TATACONSUM', 'GODREJCP', 'DABUR'
        ]
    
    def get_trending_stocks(self) -> pd.DataFrame:
        """Get trending stocks data."""
        try:
            url = f"{self.api_base_url}/trending"
            response = self._make_request(url)
            data = response.json()
            
            trending_data = []
            
            # Process top gainers
            if 'trending_stocks' in data and 'top_gainers' in data['trending_stocks']:
                for stock in data['trending_stocks']['top_gainers']:
                    trending_data.append({
                        'symbol': stock.get('ticker_id', ''),
                        'company_name': stock.get('company_name', ''),
                        'price': float(stock.get('price', 0)),
                        'percent_change': float(stock.get('percent_change', 0)),
                        'category': 'gainer'
                    })
            
            # Process top losers
            if 'trending_stocks' in data and 'top_losers' in data['trending_stocks']:
                for stock in data['trending_stocks']['top_losers']:
                    trending_data.append({
                        'symbol': stock.get('ticker_id', ''),
                        'company_name': stock.get('company_name', ''),
                        'price': float(stock.get('price', 0)),
                        'percent_change': float(stock.get('percent_change', 0)),
                        'category': 'loser'
                    })
            
            return pd.DataFrame(trending_data)
            
        except Exception as e:
            self.logger.error(f"Failed to get trending stocks: {str(e)}")
            return pd.DataFrame()
    
    def get_sector_performance(self) -> pd.DataFrame:
        """Get sector-wise performance data."""
        sectors = [
            'NIFTY_BANK', 'NIFTY_IT', 'NIFTY_PHARMA', 'NIFTY_AUTO',
            'NIFTY_FMCG', 'NIFTY_METAL', 'NIFTY_ENERGY', 'NIFTY_REALTY'
        ]
        
        sector_data = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=5)
        
        for sector in sectors:
            try:
                data = self._fetch_yahoo_data(sector, start_date, end_date)
                if not data.empty:
                    latest = data.iloc[-1]
                    prev = data.iloc[-2] if len(data) > 1 else data.iloc[-1]
                    
                    sector_data.append({
                        'sector': sector.replace('NIFTY_', ''),
                        'current_price': latest['close'],
                        'previous_price': prev['close'],
                        'change_percent': ((latest['close'] - prev['close']) / prev['close']) * 100
                    })
            except Exception as e:
                self.logger.error(f"Failed to get data for sector {sector}: {str(e)}")
                continue
        
        return pd.DataFrame(sector_data)
    
    def get_market_indices(self) -> pd.DataFrame:
        """Get major market indices data."""
        indices = ['NIFTY50', 'SENSEX', 'NIFTYBANK', 'NIFTYIT']
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=2)
        
        return self.fetch_data(indices, start_date, end_date, source='yahoo')
    
    def search_stocks(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for stocks by name or symbol.
        
        Args:
            query: Search query
            
        Returns:
            List of matching stocks
        """
        try:
            url = f"{self.api_base_url}/industry_search"
            params = {'query': query}
            
            response = self._make_request(url, params=params)
            data = response.json()
            
            results = []
            for item in data[:10]:  # Limit to top 10 results
                results.append({
                    'symbol': item.get('exchangeCodeNsi', ''),
                    'company_name': item.get('commonName', ''),
                    'industry': item.get('mgIndustry', ''),
                    'sector': item.get('mgSector', ''),
                    'exchange': 'NSE'
                })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Stock search failed for query '{query}': {str(e)}")
            return []