import pandas_datareader.data as web
import pandas as pd
import datetime
import time
import yfinance as yf

def get_all_data():
    """
    Fetches all required data from FRED (Federal Reserve Economic Data) and Yahoo Finance.
    """
    start_date = datetime.datetime.now() - datetime.timedelta(days=365*5) # 5 years
    end_date = datetime.datetime.now()

    # Key: Internal Name (used in dashboard), Value: FRED Series ID or Yahoo Ticker
    # We will use FRED for everything possible, and Yahoo for others.
    
    # 1. FRED Data (Macro)
    fred_series = {
        # Growth
        'GDP_Growth': 'A191RL1Q225SBEA', # Real GDP: Percent Change from Preceding Period, Quarterly, SAAR
        'Industrial_Production': 'INDPRO', # Industrial Production: Total Index
        
        # Inflation
        'CPI': 'CPIAUCSL',      # Consumer Price Index for All Urban Consumers: All Items
        'Core_CPI': 'CPILFESL', # Consumer Price Index for All Urban Consumers: All Items Less Food and Energy
        'PPI': 'PPIFIS',        # Producer Price Index by Commodity: Final Demand
        
        # Labor
        'Unemployment': 'UNRATE',   # Unemployment Rate
        'Nonfarm_Payrolls': 'PAYEMS', # All Employees, Total Nonfarm
        'Hourly_Earnings': 'CES0500000003', # Average Hourly Earnings of All Employees, Total Private
        
        # Monetary / Rates
        'Fed_Funds': 'FEDFUNDS',    # Federal Funds Effective Rate
        'US10Y': 'DGS10',           # 10-Year Treasury Constant Maturity Rate
        'US2Y': 'DGS2',             # 2-Year Treasury Constant Maturity Rate
        'T10Y2Y': 'T10Y2Y',         # 10-Year Treasury Constant Maturity Minus 2-Year Treasury Constant Maturity
        'T10YIE': 'T10YIE',         # 10-Year Breakeven Inflation Rate
        'High_Yield_Spread': 'BAMLH0A0HYM2', # ICE BofA US High Yield Index Option-Adjusted Spread
        'ECB_Rate': 'ECB_Rate_Proxy', # FRED doesn't have a direct daily ECB rate easily. We might skip or find proxy. 
                                      # Actually 'ECBDFR' (Deposit Facility) or similar might exist but often discontinued. 
                                      # Let's skip ECB for now to avoid errors, or use a static placeholder if needed.
        
        # FX & Liquidity
        'DXY': 'DTWEXBGS',          # Nominal Broad U.S. Dollar Index
        'USD_EUR': 'DEXUSEU',       # U.S. Dollars to Euro
        'USD_JPY': 'DEXJPUS',       # Japanese Yen to U.S. Dollar
        'USD_CNY': 'DEXCHUS',       # Chinese Yuan Renminbi to U.S. Dollar
        'USD_GBP': 'DEXUSUK',       # U.S. Dollars to U.K. Pound Sterling
        
        # Markets (FRED has some, but Yahoo is better for daily open/close/high/low if needed, but for simple trends FRED is stable)
        'SP500': 'SP500',           # S&P 500
        'NASDAQ100': 'NASDAQ100',   # NASDAQ 100
        'BTC': 'CBBTCUSD',          # Coinbase Bitcoin
        'VIX': 'VIXCLS',            # CBOE Volatility Index (VIX)
        'Oil': 'DCOILWTICO',        # Crude Oil Prices: West Texas Intermediate (WTI)
        # 'Gold': 'GOLDPMGBD228NLBM', # Gold Fixing Price 3:00 PM (London) - Replaced by Yahoo Futures
        
        # Economic Indicators
        'ISM_PMI': 'NAPM',          # ISM Manufacturing PMI (Composite Index)
        'Consumer_Sentiment': 'UMCSENT', # University of Michigan: Consumer Sentiment
        
        # China Data (Limited on FRED)
        'China_GDP': 'CHNGDPNQDSMEI', # GDP for China (Quarterly)
        'China_CPI': 'CHNCPIALLMINMEI', # CPI for China (Monthly)
    }

    print("Fetching data from FRED...")
    
    data_store = {}
    
    for name, series_id in fred_series.items():
        if series_id == 'ECB_Rate_Proxy': continue
        
        try:
            df = web.DataReader(series_id, 'fred', start_date, end_date)
            df.columns = ['Close']
            df = df.dropna()
            data_store[name] = df
        except Exception as e:
            print(f"Error fetching {name} ({series_id}): {e}")
            
    # 2. Yahoo Finance Data (Real-time / Missing in FRED)
    yahoo_tickers = {
        'SSE': '000001.SS', # Shanghai Composite
        'Gold': 'GC=F'      # Gold Futures (COMEX)
    }
    
    print("Fetching data from Yahoo Finance...")
    for name, ticker in yahoo_tickers.items():
        try:
            df = yf.download(ticker, start=start_date, end=end_date, progress=False)
            
            # Handle Yahoo MultiIndex columns if present
            if isinstance(df.columns, pd.MultiIndex):
                try:
                    # Try to get Close column. Recent yfinance returns (Price, Ticker)
                    if 'Close' in df.columns.get_level_values(0):
                        df = df.xs('Close', level=0, axis=1)
                except:
                    pass
            
            # Keep only Close
            if 'Close' in df.columns:
                df = df[['Close']]
            elif 'Adj Close' in df.columns:
                df = df[['Adj Close']].rename(columns={'Adj Close': 'Close'})
                
            # Final Cleanup
            if isinstance(df, pd.Series):
                df = df.to_frame(name='Close')
            
            # Ensure single column named Close
            if df.shape[1] > 0:
                df = df.iloc[:, 0].to_frame(name='Close')
            
            df = df.dropna()
            
            if not df.empty:
                data_store[name] = df
            else:
                print(f"Warning: No data for {name} ({ticker})")
                
        except Exception as e:
            print(f"Error fetching {name} ({ticker}) from Yahoo: {e}")

    return data_store, {} # Return empty dict for second value to maintain compatibility or just change signature

# Deprecated/Unused functions
def fetch_market_data(tickers, period="5y"):
    return {}

def fetch_fred_data(series_ids, start_date):
    return {}

if __name__ == "__main__":
    d, _ = get_all_data()
    for k, v in d.items():
        print(f"{k}: {v.shape}, Last: {v.iloc[-1]['Close']:.2f} Date: {v.index[-1].date()}")
