import pandas_datareader.data as web
import datetime

start = datetime.datetime(2023, 1, 1)
end = datetime.datetime.now()

series = {
    'DGS10': 'US 10Y',
    'T10YIE': '10Y Breakeven',
    'SP500': 'S&P 500',
    'NASDAQ100': 'NASDAQ 100', # Might not exist
    'NASDAQCOM': 'NASDAQ Composite',
    'CBBTCUSD': 'Bitcoin',
    'DTWEXBGS': 'Dollar Index (Broad)',
    'DTWEXM': 'Dollar Index (Major)',
    'DEXUSEU': 'USD/EUR', # U.S. Dollars to Euro
    'DEXJPUS': 'JPY/USD', # Japanese Yen to U.S. Dollar
    'DEXUSUK': 'USD/GBP'  # U.S. Dollars to U.K. Pound Sterling
}

for s, name in series.items():
    try:
        df = web.DataReader(s, 'fred', start, end)
        print(f"SUCCESS: {s} ({name}) - {len(df)} rows")
    except Exception as e:
        print(f"FAILED: {s} ({name}) - {e}")
