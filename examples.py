"""
Example Usage of Sharia Stock Screener
"""

import asyncio
from api.routes.screening import screen_stock
from core.data.idx_fetcher import search_stocks
from core.screener.purification import calculate_dividend_purification


async def example_screen_single_stock():
    """Example: Screen a single stock"""
    print("\n" + "="*60)
    print("Example 1: Screen Single Stock - TLKM (Telkom)")
    print("="*60)
    
    result = await screen_stock("TLKM", use_cache=False)
    
    if result.success:
        data = result.data
        print(f"\nTicker: {data['ticker']}")
        print(f"Company: {data['company_name']}")
        print(f"\nCompliance Decision: {data['compliance_decision'].upper()}")
        print(f"Summary: {data['summary']}")
        print(f"\nBusiness Activity: {data['business_activity']['status']}")
        print(f"Financial Ratios: {data['financial_ratios']['status']}")
        print(f"\nPurification Required: {data['income_purification']['requires_purification']}")
        
        if data['income_purification']['requires_purification']:
            print(f"Purification Percentage: {data['income_purification']['percentage']}%")
        
        print(f"\nOJK ISSI Status: {data['ojk_issi_validation']['message']}")
        
        print("\nRecommendations:")
        for i, rec in enumerate(data['recommendations'], 1):
            print(f"  {i}. {rec}")
    else:
        print(f"Error: {result.error}")


async def example_search_stocks():
    """Example: Search for stocks"""
    print("\n" + "="*60)
    print("Example 2: Search Stocks")
    print("="*60)
    
    results = search_stocks("Bank", limit=5)
    
    print(f"\nFound {len(results)} results for 'Bank':")
    for stock in results:
        print(f"  - {stock['ticker']}: {stock['name']}")


def example_calculate_purification():
    """Example: Calculate dividend purification"""
    print("\n" + "="*60)
    print("Example 3: Calculate Dividend Purification")
    print("="*60)
    
    dividend_amount = 10_000_000  # Rp 10 million
    purification_pct = 3.5  # 3.5%
    
    result = calculate_dividend_purification(dividend_amount, purification_pct)
    
    print(f"\nDividend Received: Rp {result['dividend_received']:,.2f}")
    print(f"Purification Percentage: {result['purification_percentage']}%")
    print(f"Amount to Purify (donate): Rp {result['amount_to_purify']:,.2f}")
    print(f"Amount to Keep: Rp {result['amount_to_keep']:,.2f}")
    print(f"\n{result['message']}")


async def main():
    """Run all examples"""
    print("\n🕌 Sharia Stock Screener - Usage Examples")
    print("="*60)
    
    # Example 1: Screen single stock
    await example_screen_single_stock()
    
    # Example 2: Search stocks
    await example_search_stocks()
    
    # Example 3: Calculate purification
    example_calculate_purification()
    
    print("\n" + "="*60)
    print("✅ Examples completed!")
    print("\nFor more features, check the API documentation at:")
    print("http://localhost:8000/docs")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
