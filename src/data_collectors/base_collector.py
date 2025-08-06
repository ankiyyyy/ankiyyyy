"""
Base Data Collector

Abstract base class for all data collectors in the Indian Multi-Asset Indicator.
"""

import abc
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import yaml


class BaseDataCollector(abc.ABC):
    """
    Abstract base class for all data collectors.
    
    This class provides common functionality for data collection including:
    - HTTP session management with retries
    - Rate limiting
    - Caching
    - Error handling
    - Logging
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the base data collector.
        
        Args:
            config_path: Path to the configuration file
        """
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        self.session = self._setup_session()
        self.last_request_time = 0
        self.rate_limit_delay = 1.0  # seconds between requests
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            self.logger.warning(f"Config file {config_path} not found. Using defaults.")
            return {}
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the data collector."""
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
    
    def _setup_session(self) -> requests.Session:
        """Setup HTTP session with retry strategy."""
        session = requests.Session()
        
        # Retry strategy
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "OPTIONS"],
            backoff_factor=1
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set headers
        session.headers.update({
            'User-Agent': 'Indian-Multi-Asset-Indicator/1.0.0',
            'Accept': 'application/json',
            'Accept-Encoding': 'gzip, deflate'
        })
        
        return session
    
    def _rate_limit(self):
        """Implement rate limiting between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - time_since_last_request
            time.sleep(sleep_time)
            
        self.last_request_time = time.time()
    
    def _make_request(self, url: str, params: Optional[Dict] = None, 
                     headers: Optional[Dict] = None) -> requests.Response:
        """
        Make HTTP request with rate limiting and error handling.
        
        Args:
            url: URL to request
            params: Query parameters
            headers: Additional headers
            
        Returns:
            Response object
            
        Raises:
            requests.RequestException: If request fails
        """
        self._rate_limit()
        
        try:
            response = self.session.get(url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            self.logger.error(f"Request failed for {url}: {str(e)}")
            raise
    
    def _validate_date_range(self, start_date: Union[str, datetime], 
                           end_date: Union[str, datetime]) -> tuple:
        """
        Validate and convert date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Tuple of (start_date, end_date) as datetime objects
        """
        if isinstance(start_date, str):
            start_date = pd.to_datetime(start_date)
        if isinstance(end_date, str):
            end_date = pd.to_datetime(end_date)
            
        if start_date > end_date:
            raise ValueError("Start date cannot be after end date")
            
        if end_date > datetime.now():
            self.logger.warning("End date is in the future, adjusting to today")
            end_date = datetime.now()
            
        return start_date, end_date
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize DataFrame.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        if df.empty:
            return df
            
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Sort by date if date column exists
        date_columns = ['date', 'Date', 'timestamp', 'Timestamp']
        date_col = None
        for col in date_columns:
            if col in df.columns:
                date_col = col
                break
                
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            df = df.set_index(date_col)
            
        # Convert numeric columns
        numeric_columns = df.select_dtypes(include=['object']).columns
        for col in numeric_columns:
            try:
                df[col] = pd.to_numeric(df[col], errors='ignore')
            except:
                pass
                
        return df
    
    @abc.abstractmethod
    def fetch_data(self, symbols: List[str], start_date: datetime, 
                   end_date: datetime, **kwargs) -> pd.DataFrame:
        """
        Fetch data for given symbols and date range.
        
        Args:
            symbols: List of symbols to fetch
            start_date: Start date
            end_date: End date
            **kwargs: Additional parameters
            
        Returns:
            DataFrame with fetched data
        """
        pass
    
    @abc.abstractmethod
    def get_available_symbols(self) -> List[str]:
        """
        Get list of available symbols.
        
        Returns:
            List of available symbols
        """
        pass
    
    def get_latest_data(self, symbols: List[str], **kwargs) -> pd.DataFrame:
        """
        Get latest data for given symbols.
        
        Args:
            symbols: List of symbols
            **kwargs: Additional parameters
            
        Returns:
            DataFrame with latest data
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=1)
        
        return self.fetch_data(symbols, start_date, end_date, **kwargs)
    
    def validate_symbols(self, symbols: List[str]) -> List[str]:
        """
        Validate symbols against available symbols.
        
        Args:
            symbols: List of symbols to validate
            
        Returns:
            List of valid symbols
        """
        available_symbols = self.get_available_symbols()
        valid_symbols = [s for s in symbols if s in available_symbols]
        
        invalid_symbols = set(symbols) - set(valid_symbols)
        if invalid_symbols:
            self.logger.warning(f"Invalid symbols: {invalid_symbols}")
            
        return valid_symbols