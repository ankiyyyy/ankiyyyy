#!/usr/bin/env python3
"""
Indian Multi-Asset Indicator - Main Entry Point

This script demonstrates the usage of the Indian Multi-Asset Indicator
inspired by JP Morgan's Multi-Asset Strategy methodology.
"""

import sys
import os
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.indicators import MultiAssetIndicator
from src.data_collectors import EquityDataCollector, CommodityDataCollector
import pandas as pd


def setup_logging():
    """Setup logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/indian_multiasset.log')
        ]
    )


def create_directories():
    """Create necessary directories."""
    directories = ['data', 'logs', 'output']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)


def print_banner():
    """Print application banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                 Indian Multi-Asset Indicator                 ║
    ║            Inspired by JP Morgan's Multi-Asset Strategy       ║
    ║                                                              ║
    ║  Comprehensive market analysis for Indian financial markets  ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_indicator_summary(indicator_result):
    """Print a formatted summary of the indicator results."""
    print("\n" + "="*70)
    print("                    INDICATOR SUMMARY")
    print("="*70)
    
    # Overall Score
    overall_score = indicator_result['overall_score']
    print(f"\n📊 OVERALL MARKET SCORE: {overall_score:.1f}/100")
    
    # Score interpretation
    if overall_score >= 75:
        interpretation = "🟢 STRONG BULLISH"
    elif overall_score >= 60:
        interpretation = "🟡 MODERATELY BULLISH"
    elif overall_score >= 40:
        interpretation = "⚪ NEUTRAL"
    elif overall_score >= 25:
        interpretation = "🟠 MODERATELY BEARISH"
    else:
        interpretation = "🔴 BEARISH"
    
    print(f"Market Sentiment: {interpretation}")
    
    # Component Scores
    print(f"\n📈 COMPONENT SCORES:")
    component_scores = indicator_result['component_scores']
    print(f"   • Equity Markets:     {component_scores['equity']:.1f}/100")
    print(f"   • Bond Markets:       {component_scores['bonds']:.1f}/100") 
    print(f"   • Commodities:        {component_scores['commodities']:.1f}/100")
    print(f"   • Economic Factors:   {component_scores['economic']:.1f}/100")
    
    # Asset Allocation
    print(f"\n💼 RECOMMENDED ASSET ALLOCATION:")
    allocation = indicator_result['asset_allocation']
    print(f"   • Equities:           {allocation['equities']:.1%}")
    print(f"   • Fixed Income:       {allocation['fixed_income']:.1%}")
    print(f"   • Commodities:        {allocation['commodities']:.1%}")
    print(f"   • Alternatives:       {allocation['alternatives']:.1%}")
    print(f"   • Cash:               {allocation['cash']:.1%}")
    
    # Risk Assessment
    print(f"\n⚠️  RISK ASSESSMENT:")
    risk_assessment = indicator_result['risk_assessment']
    print(f"   • Risk Level:         {risk_assessment['risk_level']}")
    print(f"   • Risk Score:         {risk_assessment['risk_score']:.1f}/100")
    
    if risk_assessment['key_risks']:
        print(f"   • Key Risks:")
        for risk in risk_assessment['key_risks']:
            print(f"     - {risk}")
    
    # Market Outlook
    print(f"\n🔮 MARKET OUTLOOK:")
    outlook = indicator_result['market_outlook']
    print(f"   • Outlook:            {outlook['outlook']}")
    print(f"   • Confidence:         {outlook['confidence']}")
    print(f"   • Recommendation:     {outlook['recommendation']}")
    
    print(f"\n⏰ Last Updated: {indicator_result['timestamp']}")
    print("="*70)


def demonstrate_data_collectors():
    """Demonstrate individual data collectors."""
    print("\n🔄 Demonstrating Data Collectors...")
    
    try:
        # Equity Data
        print("\n📈 Fetching Equity Data...")
        equity_collector = EquityDataCollector()
        trending_stocks = equity_collector.get_trending_stocks()
        
        if not trending_stocks.empty:
            print(f"   • Found {len(trending_stocks)} trending stocks")
            gainers = trending_stocks[trending_stocks['category'] == 'gainer']
            if not gainers.empty:
                top_gainer = gainers.iloc[0]
                print(f"   • Top Gainer: {top_gainer['company_name']} (+{top_gainer['percent_change']:.2f}%)")
        
        # Commodity Data
        print("\n🥇 Fetching Commodity Data...")
        commodity_collector = CommodityDataCollector()
        commodity_performance = commodity_collector.get_commodity_performance()
        
        if not commodity_performance.empty:
            print(f"   • Analyzed {len(commodity_performance)} commodities")
            best_performer = commodity_performance.loc[commodity_performance['total_return_30d'].idxmax()]
            print(f"   • Best 30-day Performance: {best_performer['commodity']} ({best_performer['total_return_30d']:.2f}%)")
        
        gold_silver_ratio = commodity_collector.get_gold_silver_ratio()
        if gold_silver_ratio:
            print(f"   • Gold-Silver Ratio: {gold_silver_ratio:.2f}")
    
    except Exception as e:
        print(f"   ⚠️  Error demonstrating data collectors: {str(e)}")


def save_results(indicator_result, filename=None):
    """Save indicator results to JSON file."""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/indicator_results_{timestamp}.json"
    
    try:
        with open(filename, 'w') as f:
            json.dump(indicator_result, f, indent=2, default=str)
        print(f"\n💾 Results saved to: {filename}")
    except Exception as e:
        print(f"⚠️  Error saving results: {str(e)}")


def main():
    """Main function to run the Indian Multi-Asset Indicator."""
    try:
        # Setup
        create_directories()
        setup_logging()
        print_banner()
        
        # Initialize the indicator
        print("🚀 Initializing Indian Multi-Asset Indicator...")
        indicator = MultiAssetIndicator()
        
        # Demonstrate data collectors
        demonstrate_data_collectors()
        
        # Calculate the main indicator
        print("\n🧮 Calculating Multi-Asset Indicator...")
        print("   This may take a few moments as we gather data from multiple sources...")
        
        indicator_result = indicator.calculate_indicator(lookback_days=252)
        
        # Display results
        print_indicator_summary(indicator_result)
        
        # Save results
        save_results(indicator_result)
        
        # Additional analysis
        print("\n📊 Additional Analysis:")
        
        # Get historical scores (simplified for demo)
        try:
            historical_scores = indicator.get_historical_scores(days=10)
            if not historical_scores.empty:
                avg_score = historical_scores['overall_score'].mean()
                print(f"   • 10-day Average Score: {avg_score:.1f}")
                
                latest_score = historical_scores['overall_score'].iloc[-1]
                trend = "📈 Improving" if latest_score > avg_score else "📉 Declining"
                print(f"   • Recent Trend: {trend}")
        except Exception as e:
            print(f"   ⚠️  Could not calculate historical trend: {str(e)}")
        
        print("\n✅ Analysis Complete!")
        print("\nNext Steps:")
        print("   1. Review the asset allocation recommendations")
        print("   2. Consider the risk factors identified")
        print("   3. Monitor key economic and market indicators")
        print("   4. Rerun the analysis regularly for updated insights")
        
        return indicator_result
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Analysis interrupted by user.")
        return None
    except Exception as e:
        logging.error(f"Error in main execution: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
        print("\nTroubleshooting:")
        print("   1. Check your internet connection")
        print("   2. Verify API endpoints are accessible")
        print("   3. Review the logs for detailed error information")
        return None


if __name__ == "__main__":
    # Run the main indicator
    result = main()
    
    if result:
        print(f"\n🎯 Final Score: {result['overall_score']:.1f}/100")
        print("Thank you for using the Indian Multi-Asset Indicator!")
    else:
        print("\n⚠️  Analysis could not be completed.")
        sys.exit(1)