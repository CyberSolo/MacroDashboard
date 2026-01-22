import data
import analysis
import json
import sys

def main():
    try:
        # Fetch Data
        market_data, fred_data = data.get_all_data()
        
        # Check if we have all necessary data
        required_market = ['^TNX', 'DX-Y.NYB', '^NDX', '^GSPC', 'BTC-USD']
        required_fred = ['T10YIE']
        
        for t in required_market:
            if t not in market_data or market_data[t].empty:
                print(f"Error: Missing data for {t}")
                return
        for t in required_fred:
            if t not in fred_data or fred_data[t].empty:
                print(f"Error: Missing data for {t}")
                return

        # Run Analysis
        # 1. US 10Y
        r1 = analysis.analyze_us10y(market_data['^TNX'])
        
        # 2. Real Yield
        r2 = analysis.analyze_real_yield(market_data['^TNX'], fred_data['T10YIE'])
        
        # 3. DXY
        r3 = analysis.analyze_dxy(market_data['DX-Y.NYB'])
        
        # 4. NASDAQ
        r4 = analysis.analyze_nasdaq(market_data['^NDX'], market_data['^GSPC'])
        
        # 5. BTC
        r5 = analysis.analyze_btc(market_data['BTC-USD'], market_data['^NDX'])
        
        # Aggregate
        results = [r1, r2, r3, r4, r5]
        agg = analysis.aggregate_signals(results)
        
        # Format Output
        output = {
            "us10y_trend": r1['trend'],
            "real_rate_state": r2['state'],
            "dxy_state": r3['state'],
            "equity_risk": r4['state'],
            "btc_relative": r5['state'],
            "macro_score": agg['total_score'],
            "macro_env": agg['environment']
        }
        
        # Print JSON
        print(json.dumps(output, indent=2))
        
        # Optional: Print detailed debug info to stderr
        # print(json.dumps([r1, r2, r3, r4, r5], indent=2), file=sys.stderr)

    except Exception as e:
        print(f"An error occurred: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
