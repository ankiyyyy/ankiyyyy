"""
Indian Multi-Asset Indicator

A comprehensive multi-asset indicator for the Indian market, inspired by 
JP Morgan's Multi-Asset Strategy methodology.
"""

__version__ = "1.0.0"
__author__ = "Indian Multi-Asset Indicator Team"
__email__ = "contact@indianmultiasset.com"

from .indicators import MultiAssetIndicator
from .data_collectors import DataCollector

__all__ = ['MultiAssetIndicator', 'DataCollector']