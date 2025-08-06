#!/usr/bin/env python3
"""
Example Usage - Indian Multi-Asset Indicator

This script demonstrates various ways to use the Indian Multi-Asset Indicator.
"""

import sys
import os
import json
from datetime import datetime, timedelta

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.indicators import MultiAssetIndicator
from src.data_collectors import (
    EquityDataCollector, 
    CommodityDataCollector, 
    BondDataCollector,
    EconomicDataCollector,
    DataAggregator
)


def example_1_basic_indicator():
    """Example 1: Basic Multi-Asset Indicator Usage"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Multi-Asset Indicator")
    print("="*60)
    
    try:
        # Initialize the indicator
        indicator = MultiAssetIndicator()
        
        # Calculate the indicator
        result = indicator.calculate_indicator(lookback_days=90)  # 3 months
        
        # Display key results
        print(f"Overall Market Score: {result['overall_score']:.1f}/100")
        print(f"Market Outlook: {result['market_outlook']['outlook']}")
        print(f"Risk Level: {result['risk_assessment']['risk_level']}")
        
        # Show component scores
        print("\nComponent Breakdown:")
        for component, score in result['component_scores'].items():
            print(f"  {component.capitalize()}: {score:.1f}/100")
        
        # Show recommended allocation
        print("\nRecommended Asset Allocation:")
        for asset, weight in result['asset_allocation'].items():
            print(f"  {asset.replace('_', ' ').title()}: {weight:.1%}")
            
        return result
        
    except Exception as e:
        print(f"Error in Example 1: {str(e)}")
        return None


def example_2_individual_collectors():
    """Example 2: Using Individual Data Collectors"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Individual Data Collectors")
    print("="*60)
    
    # Equity Data Collector
    print("\n📈 EQUITY DATA:")
    try:
        equity_collector = EquityDataCollector()
        
        # Get trending stocks
        trending = equity_collector.get_trending_stocks()
        if not trending.empty:
            print(f"Found {len(trending)} trending stocks")
            
            # Show top gainers
            gainers = trending[trending['category'] == 'gainer']
            if not gainers.empty:
                print("Top Gainers:")
                for _, stock in gainers.head(3).iterrows():
                    print(f"  • {stock['company_name']}: +{stock['percent_change']:.2f}%")
        
        # Get sector performance
        sectors = equity_collector.get_sector_performance()
        if not sectors.empty:
            best_sector = sectors.loc[sectors['change_percent'].idxmax()]
            worst_sector = sectors.loc[sectors['change_percent'].idxmin()]
            print(f"Best Performing Sector: {best_sector['sector']} (+{best_sector['change_percent']:.2f}%)")
            print(f"Worst Performing Sector: {worst_sector['sector']} ({worst_sector['change_percent']:.2f}%)")
            
    except Exception as e:
        print(f"Equity data error: {str(e)}")
    
    # Commodity Data Collector
    print("\n🥇 COMMODITY DATA:")
    try:
        commodity_collector = CommodityDataCollector()
        
        # Get commodity performance
        performance = commodity_collector.get_commodity_performance()
        if not performance.empty:
            print("30-Day Commodity Performance:")
            for _, commodity in performance.iterrows():
                print(f"  • {commodity['commodity']}: {commodity['total_return_30d']:.2f}%")
        
        # Get Gold-Silver ratio
        gs_ratio = commodity_collector.get_gold_silver_ratio()
        if gs_ratio:
            print(f"Gold-Silver Ratio: {gs_ratio:.2f}")
            if gs_ratio > 80:
                print("  → High ratio suggests risk-off sentiment")
            elif gs_ratio < 60:
                print("  → Low ratio suggests risk-on sentiment")
            else:
                print("  → Ratio in normal range")
                
    except Exception as e:
        print(f"Commodity data error: {str(e)}")
    
    # Economic Data Collector
    print("\n📊 ECONOMIC DATA:")
    try:
        economic_collector = EconomicDataCollector()
        
        # Get economic momentum
        momentum = economic_collector.calculate_economic_momentum()
        if momentum:
            print(f"Economic Momentum Score: {momentum['overall_score']:.1f}/100")
            print(f"Economic Category: {momentum['category']}")
            
            print("Component Scores:")
            for component, score in momentum.get('component_scores', {}).items():
                print(f"  • {component.title()}: {score:.1f}/100")
        
        # Get inflation data
        inflation = economic_collector.get_inflation_dashboard()
        if inflation:
            cpi = inflation.get('CPI_INFLATION', {})
            if cpi:
                print(f"Current CPI Inflation: {cpi.get('current', 'N/A')}%")
                deviation = inflation.get('RBI_TARGET', {}).get('current_deviation', 0)
                print(f"Deviation from RBI Target: {deviation:.2f}%")
                
    except Exception as e:
        print(f"Economic data error: {str(e)}")


def example_3_data_aggregator():
    """Example 3: Using Data Aggregator for Comprehensive Analysis"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Data Aggregator")
    print("="*60)
    
    try:
        aggregator = DataAggregator()
        
        # Get market overview
        print("\n🌍 MARKET OVERVIEW:")
        overview = aggregator.get_market_overview()
        
        if 'error' not in overview:
            # Equity markets
            equity_markets = overview.get('equity_markets', {})
            if 'error' not in equity_markets:
                trending_count = len(equity_markets.get('trending_stocks', []))
                sector_count = len(equity_markets.get('sector_performance', []))
                print(f"  • Trending Stocks Available: {trending_count}")
                print(f"  • Sectors Analyzed: {sector_count}")
        
        # Get sector rotation signals
        print("\n🔄 SECTOR ROTATION SIGNALS:")
        rotation = aggregator.get_sector_rotation_signals()
        
        if 'error' not in rotation:
            signals = rotation.get('rotation_signals', [])
            if signals:
                print("Active Signals:")
                for signal in signals[:5]:  # Top 5 signals
                    action_color = "🟢" if "Overweight" in signal['action'] else "🔴"
                    print(f"  {action_color} {signal['sector']}: {signal['signal']} ({signal['performance']:.2f}%)")
            
            top_sector = rotation.get('top_sector')
            worst_sector = rotation.get('worst_sector')
            if top_sector and worst_sector:
                print(f"Best Sector: {top_sector}")
                print(f"Worst Sector: {worst_sector}")
        
        # Get data quality report
        print("\n📋 DATA QUALITY REPORT:")
        quality = aggregator.get_data_quality_report()
        
        if 'error' not in quality:
            print(f"Overall Quality: {quality.get('overall_quality', 'Unknown')}")
            print(f"Active Collectors: {quality.get('total_collectors', 0) - quality.get('issues_count', 0)}/{quality.get('total_collectors', 0)}")
            
            # Show collector status
            for collector, status in quality.get('collectors_status', {}).items():
                status_icon = "✅" if status.get('status') == 'Active' else "❌"
                print(f"  {status_icon} {collector.title()}: {status.get('status', 'Unknown')}")
                
    except Exception as e:
        print(f"Data aggregator error: {str(e)}")


def example_4_historical_analysis():
    """Example 4: Historical Analysis and Trends"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Historical Analysis")
    print("="*60)
    
    try:
        indicator = MultiAssetIndicator()
        
        # Get historical scores
        print("\n📈 HISTORICAL TREND ANALYSIS:")
        historical = indicator.get_historical_scores(days=7)  # Last 7 days
        
        if not historical.empty:
            print("Recent Scores:")
            for _, row in historical.tail(5).iterrows():  # Last 5 days
                date = row['date']
                score = row['overall_score']
                print(f"  {date}: {score:.1f}/100")
            
            # Calculate trend
            recent_avg = historical.tail(3)['overall_score'].mean()
            earlier_avg = historical.head(3)['overall_score'].mean()
            
            if recent_avg > earlier_avg + 2:
                trend = "📈 Improving"
            elif recent_avg < earlier_avg - 2:
                trend = "📉 Declining"
            else:
                trend = "➡️ Stable"
            
            print(f"Recent Trend: {trend}")
            print(f"Average Score (Last 3 days): {recent_avg:.1f}")
            print(f"Average Score (First 3 days): {earlier_avg:.1f}")
        
        # Component analysis
        if not historical.empty:
            print("\nComponent Trends:")
            components = ['equity_score', 'bond_score', 'commodity_score', 'economic_score']
            
            for component in components:
                if component in historical.columns:
                    latest = historical[component].iloc[-1]
                    avg = historical[component].mean()
                    trend_icon = "📈" if latest > avg else "📉" if latest < avg else "➡️"
                    component_name = component.replace('_score', '').title()
                    print(f"  {trend_icon} {component_name}: {latest:.1f} (avg: {avg:.1f})")
                    
    except Exception as e:
        print(f"Historical analysis error: {str(e)}")


def example_5_custom_analysis():
    """Example 5: Custom Analysis and Filtering"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Custom Analysis")
    print("="*60)
    
    try:
        # Custom equity analysis
        print("\n🎯 CUSTOM EQUITY ANALYSIS:")
        equity_collector = EquityDataCollector()
        
        # Search for specific stocks
        search_results = equity_collector.search_stocks("Reliance")
        if search_results:
            print("Search Results for 'Reliance':")
            for result in search_results[:3]:
                print(f"  • {result['company_name']} ({result['symbol']})")
                print(f"    Sector: {result['sector']} | Industry: {result['industry']}")
        
        # Get specific stock data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        stock_data = equity_collector.fetch_data(['RELIANCE', 'TCS'], start_date, end_date)
        if not stock_data.empty:
            print(f"\nFetched {len(stock_data)} data points for analysis")
            
            # Calculate simple performance metrics
            for symbol in ['RELIANCE', 'TCS']:
                symbol_data = stock_data[stock_data['Symbol'] == symbol]
                if not symbol_data.empty and len(symbol_data) > 1:
                    first_price = symbol_data.iloc[0]['close']
                    last_price = symbol_data.iloc[-1]['close']
                    performance = ((last_price - first_price) / first_price) * 100
                    
                    print(f"{symbol}: {performance:+.2f}% (30-day)")
        
        # Custom risk analysis
        print("\n⚠️ CUSTOM RISK ANALYSIS:")
        
        # Calculate simple volatility for major index
        nifty_data = equity_collector.fetch_data(['NIFTY50'], start_date, end_date)
        if not nifty_data.empty and len(nifty_data) > 10:
            returns = nifty_data['close'].pct_change().dropna()
            volatility = returns.std() * (252 ** 0.5) * 100  # Annualized
            
            print(f"NIFTY 50 Volatility (30-day): {volatility:.2f}%")
            
            if volatility > 25:
                risk_level = "High"
            elif volatility > 15:
                risk_level = "Medium"
            else:
                risk_level = "Low"
                
            print(f"Risk Assessment: {risk_level}")
            
            # VaR calculation
            var_95 = abs(returns.quantile(0.05)) * 100
            print(f"Daily VaR (95%): {var_95:.2f}%")
            
    except Exception as e:
        print(f"Custom analysis error: {str(e)}")


def save_example_results(results: dict, filename: str = None):
    """Save example results to file"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"example_results_{timestamp}.json"
    
    try:
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\n💾 Example results saved to: {filename}")
    except Exception as e:
        print(f"Error saving results: {str(e)}")


def main():
    """Run all examples"""
    print("🚀 Indian Multi-Asset Indicator - Example Usage")
    print("=" * 60)
    
    results = {}
    
    # Run examples
    try:
        results['basic_indicator'] = example_1_basic_indicator()
        example_2_individual_collectors()
        example_3_data_aggregator()
        example_4_historical_analysis()
        example_5_custom_analysis()
        
        # Save results
        if results['basic_indicator']:
            save_example_results(results)
        
        print("\n✅ All examples completed successfully!")
        print("\nKey Takeaways:")
        print("1. The Multi-Asset Indicator provides a comprehensive market view")
        print("2. Individual collectors can be used for specific analysis")
        print("3. Data aggregator offers unified access to all market data")
        print("4. Historical analysis helps identify trends")
        print("5. Custom analysis allows for specific research needs")
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
    except Exception as e:
        print(f"\nError running examples: {str(e)}")


if __name__ == "__main__":
    main()