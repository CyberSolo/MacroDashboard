import yfinance as yf
import pandas_datareader.data as web
import pandas as pd
import datetime
import time

def fetch_market_data(tickers, period="5y"):
    """
    Fetches historical data for a list of tickers using yfinance.
    Returns a dictionary of DataFrames.
    """
    data = {}
    for ticker in tickers:
        retries = 3
        for attempt in range(retries):
            try:
                # Fetch data
                df = yf.Ticker(ticker).history(period=period)
                if df.empty:
                    print(f"Warning: No data found for {ticker} (Attempt {attempt+1}/{retries})")
                    if attempt < retries - 1:
                        time.sleep(2)
                        continue
                else:
                    # Ensure index is datetime
                    df.index = pd.to_datetime(df.index)
                    # Remove timezone info if present
                    if df.index.tz is not None:
                        df.index = df.index.tz_localize(None)
                    data[ticker] = df
                    break # Success
            except Exception as e:
                print(f"Error fetching {ticker}: {e} (Attempt {attempt+1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(2 * (attempt + 1)) # Exponential backoff
        
        # Polite delay between tickers
        time.sleep(1)
            
    return data

def fetch_fred_data(series_ids, start_date):
    """
    Fetches data from FRED using pandas_datareader.
    Returns a dictionary of DataFrames.
    """
    data = {}
    end_date = datetime.datetime.now()
    for series_id in series_ids:
        try:
            df = web.DataReader(series_id, 'fred', start_date, end_date)
            data[series_id] = df
        except Exception as e:
            print(f"Error fetching FRED series {series_id}: {e}")
    return data

def get_all_data():
    # Define symbols
    # US 10Y Yield: ^TNX
    # DXY: DX-Y.NYB
    # NASDAQ: ^NDX
    # SPX: ^GSPC
    # BTC: BTC-USD
    market_tickers = ['^TNX', 'DX-Y.NYB', '^NDX', '^GSPC', 'BTC-USD']
    
    # FRED Series
    # 10Y Breakeven: T10YIE
    fred_series = ['T10YIE']
    
    start_date_fred = datetime.datetime.now() - datetime.timedelta(days=365*5) # 5 years
    
    print("Fetching market data...")
    market_data = fetch_market_data(market_tickers)
    
    print("Fetching FRED data...")
    fred_data = fetch_fred_data(fred_series, start_date_fred)
    
    return market_data, fred_data

if __name__ == "__main__":
    m_data, f_data = get_all_data()
    for k, v in m_data.items():
        print(f"{k}: {v.shape}")
    for k, v in f_data.items():
        print(f"{k}: {v.shape}")
