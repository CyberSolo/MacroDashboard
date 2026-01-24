import pandas as pd
import numpy as np
import ta

def calculate_sma(series, window):
    return ta.trend.SMAIndicator(close=series, window=window).sma_indicator()

def calculate_ema(series, window):
    return ta.trend.EMAIndicator(close=series, window=window).ema_indicator()

def calculate_adx(high, low, close, window=14):
    return ta.trend.ADXIndicator(high=high, low=low, close=close, window=window).adx()

def get_latest_state(df):
    """Returns the last row of the dataframe as a dict/series"""
    return df.iloc[-1]

def analyze_us10y(df):
    """
    Chart 1: US 10Y Treasury Yield
    """
    # Work on a copy
    df = df.copy()
    close = df['Close']
    
    # Indicators
    df['SMA_50'] = calculate_sma(close, 50)
    df['SMA_200'] = calculate_sma(close, 200)
    
    # Derived States (using last row)
    last = df.iloc[-1]
    
    trend_up = (last['Close'] > last['SMA_50']) and (last['SMA_50'] > last['SMA_200'])
    trend_down = (last['Close'] < last['SMA_50']) and (last['SMA_50'] < last['SMA_200'])
    
    trend_state = "flat"
    signal = "neutral"
    score = 0
    
    if trend_up:
        trend_state = "上升"
        signal = "利空"
        score = -1
        summary = "美债收益率上升（压制风险资产）"
    elif trend_down:
        trend_state = "下降"
        signal = "利多"
        score = 1
        summary = "美债收益率下降（利好风险资产）"
    else:
        trend_state = "震荡"
        signal = "中性"
        summary = "美债收益率震荡/中性"
    
    return {
        "chart": "US 10Y",
        "name": "US10Y",
        "trend": trend_state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "close": last['Close'],
            "sma50": last['SMA_50'],
            "sma200": last['SMA_200']
        },
        "plot_data": df[['Close']]
    }

def analyze_real_yield(nominal_df, breakeven_df):
    """
    Chart 2: US 10Y Real Yield
    Nominal: ^TNX (Yield Index, e.g. 4.25)
    Breakeven: T10YIE (Percent, e.g. 2.30)
    """
    # Align data
    # Rename columns to avoid collision
    nom = nominal_df[['Close']].rename(columns={'Close': 'Nominal'})
    be = breakeven_df[['Close']].rename(columns={'Close': 'Breakeven'}) # Renamed to Breakeven
    
    # Combine
    combined = pd.concat([nom, be], axis=1)
    
    # Forward fill missing data (e.g. FRED lag)
    combined = combined.ffill().dropna()
    
    # Calculate Real Yield
    combined['Real_Yield'] = combined['Nominal'] - combined['Breakeven']
    
    close = combined['Real_Yield']
    
    # Indicators
    combined['SMA_50'] = calculate_sma(close, 50)
    combined['SMA_200'] = calculate_sma(close, 200)
    
    last = combined.iloc[-1]
    
    # Derived States
    real_rate_high = last['Real_Yield'] > 1.5
    real_rate_falling = (last['Real_Yield'] < last['SMA_50']) and (last['SMA_50'] < last['SMA_200'])
    real_rate_rising = (last['Real_Yield'] > last['SMA_50']) and (last['SMA_50'] > last['SMA_200'])
    
    state = "中性"
    signal = "中性"
    score = 0
    
    if real_rate_rising:
        state = "上升"
    elif real_rate_falling:
        state = "下降"
        
    if real_rate_high and real_rate_rising:
        signal = "重大利空"
        score = -2
        summary = "实际利率高位上行（金融条件紧缩）"
    elif real_rate_falling:
        signal = "利多"
        score = 1
        summary = "实际利率下降（金融条件宽松）"
    elif state == "上升":
        summary = "实际利率上升（需警惕）"
    else:
        summary = "实际利率中性"
    
    return {
        "chart": "US 10Y Real Yield",
        "name": "Real_Yield",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "real_yield": last['Real_Yield'],
            "sma50": last['SMA_50'],
            "sma200": last['SMA_200']
        },
        "plot_data": combined[['Real_Yield']]
    }

def analyze_dxy(df, eur_df, jpy_df, gbp_df, cny_df=None):
    """
    Chart 3: US Dollar Index (DXY) vs Major Currencies
    """
    df = df.copy()
    close = df['Close']
    # FRED data only has Close, so we cannot calculate ADX using High/Low.
    # We will remove ADX dependency and rely on EMA trend.
    
    # Indicators
    df['EMA_20'] = calculate_ema(close, 20)
    df['EMA_50'] = calculate_ema(close, 50)
    # df['ADX'] = calculate_adx(high, low, close, 14) # Removed
    
    last = df.iloc[-1]
    
    # Simplified logic without ADX
    # Strong: EMA20 > EMA50 (Golden Cross / Bullish alignment)
    # Weak: EMA20 < EMA50 (Death Cross / Bearish alignment)
    dxy_strong = (last['EMA_20'] > last['EMA_50'])
    dxy_weak = (last['EMA_20'] < last['EMA_50'])
    
    state = "震荡"
    signal = "中性"
    score = 0
    
    if dxy_strong:
        state = "强势"
        signal = "利空"
        score = -1
        summary = "美元强势（流动性逆风）"
    elif dxy_weak:
        state = "弱势"
        signal = "利多"
        score = 1
        summary = "美元弱势（流动性顺风）"
    else:
        summary = "美元震荡/无方向"
    
    # Prepare comparison plot
    # Align all series
    # Rename for clarity
    dxy_s = df['Close'].rename("DXY")
    
    # EURUSD: FRED DEXUSEU is U.S. Dollars to one Euro.
    # So 1 EUR = x USD (e.g. 1.05). This IS the EUR value in USD.
    eur_s = eur_df['Close'].rename("EUR")
    
    # JPY: FRED DEXJPUS is Japanese Yen to One U.S. Dollar.
    # So 1 USD = x JPY (e.g. 150).
    # JPY Value in USD = 1 / DEXJPUS.
    jpy_s = (1 / jpy_df['Close']).rename("JPY")
    
    # GBP: FRED DEXUSUK is U.S. Dollars to One British Pound.
    # So 1 GBP = x USD (e.g. 1.25). This IS the GBP value in USD.
    gbp_s = gbp_df['Close'].rename("GBP")
    
    series_list = [dxy_s, eur_s, jpy_s, gbp_s]
    
    if cny_df is not None:
        # CNY: FRED DEXCHUS is Chinese Yuan to One U.S. Dollar.
        # So 1 USD = x CNY.
        # CNY Value in USD = 1 / DEXCHUS.
        cny_s = (1 / cny_df['Close']).rename("CNY")
        series_list.append(cny_s)
    
    combined = pd.concat(series_list, axis=1).dropna()
    
    # Return full data for dashboard to handle filtering/normalization
    return {
        "chart": "DXY",
        "name": "DXY",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "adx": 0, # Placeholder
            "ema20": last['EMA_20'],
            "ema50": last['EMA_50'],
            "close": last['Close']
        },
        "plot_data": combined
    }

def analyze_nasdaq(ndx_df, spx_df):
    """
    Chart 4: NASDAQ 100 (Risk Proxy)
    """
    # Align
    ndx = ndx_df[['Close']].rename(columns={'Close': 'NDX'})
    spx = spx_df[['Close']].rename(columns={'Close': 'SPX'})
    
    combined = pd.concat([ndx, spx], axis=1).dropna()
    
    combined['RS'] = combined['NDX'] / combined['SPX']
    
    # Indicators
    combined['SMA_200_NDX'] = calculate_sma(combined['NDX'], 200)
    
    # RS Indicators
    combined['SMA_50_RS'] = calculate_sma(combined['RS'], 50)
    combined['SMA_200_RS'] = calculate_sma(combined['RS'], 200)
    
    last = combined.iloc[-1]
    
    index_bull = last['NDX'] > last['SMA_200_NDX']
    rs_positive = last['SMA_50_RS'] > last['SMA_200_RS']
    rs_negative = not rs_positive # Assuming opposite
    
    signal = "中性"
    score = 0
    state = "中性" # equity_risk field
    
    if last['NDX'] < last['SMA_200_NDX']:
        signal = "利空"
        state = "熊市"
        score = -1
        summary = "科技股趋势破位（跌破200日均线）"
    elif index_bull and rs_positive:
        signal = "利多"
        state = "牛市"
        score = 1
        summary = "科技股领涨（多头趋势且跑赢标普）"
    elif index_bull and rs_negative:
        signal = "中性"
        state = "中性"
        score = 0
        summary = "科技股维持趋势但跑输标普"
    else:
        summary = "科技股走势中性"
    
    # Return full data for dashboard to handle filtering/normalization
    return {
        "chart": "NASDAQ",
        "name": "NASDAQ",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "ndx": last['NDX'],
            "spx": last['SPX'],
            "sma200_ndx": last['SMA_200_NDX'],
            "rs": last['RS'],
            "sma50_rs": last['SMA_50_RS'],
            "sma200_rs": last['SMA_200_RS']
        },
        "plot_data": combined[['NDX', 'SPX']]
    }

def analyze_btc(btc_df, ndx_df):
    """
    Chart 5: BTC Relative Strength vs NASDAQ
    """
    # Align
    btc = btc_df[['Close']].rename(columns={'Close': 'BTC'})
    ndx = ndx_df[['Close']].rename(columns={'Close': 'NDX'})
    
    # Join on index (dates). BTC has weekends, NDX doesn't.
    # We focus on when markets are open or just ffill NDX?
    # Usually relative strength is best when both assets are trading.
    # Let's inner join to only include days where both exist (weekdays).
    combined = pd.concat([btc, ndx], axis=1, join='inner')
    
    combined['Rel_Str'] = combined['BTC'] / combined['NDX']
    
    # Indicators
    combined['SMA_50'] = calculate_sma(combined['Rel_Str'], 50)
    combined['SMA_200'] = calculate_sma(combined['Rel_Str'], 200)
    
    # Highest High (120) of the Relative Strength or BTC Price?
    # Spec says: "Chart: BTC Relative Strength vs NASDAQ ... Indicators ... Highest High (120) ... breakout = close > HH(120)"
    # Usually implies breakout of the Relative Strength ratio.
    combined['HH_120'] = combined['Rel_Str'].rolling(window=120).max().shift(1) # Shift 1 to avoid including today in "past 120 days high" if strictly historical, but usually HH includes today? 
    # "breakout = close > HH(120)". If close is today's close, HH(120) is usually previous 120 days.
    # Let's use rolling max of previous days.
    
    last = combined.iloc[-1]
    
    btc_outperform = last['SMA_50'] > last['SMA_200']
    btc_underperform = last['SMA_50'] < last['SMA_200']
    
    # HH check. Note: if HH_120 includes current bar, close can never be > HH. So HH must be exclusive of current bar.
    # But rolling().max() includes current. So we compare Close > HH(prev 120).
    # I'll calculate HH on the series, but check condition carefully.
    # Let's assume HH is max of last 120 bars *including* today? No, then Close <= HH always.
    # So HH is max of *prior* 120 bars.
    
    breakout = last['Rel_Str'] > last['HH_120']
    
    signal = "中性"
    score = 0
    state = "中性" # btc_relative
    
    if btc_outperform:
        state = "跑赢"
        if breakout:
            signal = "强力利多"
            score = 2
            summary = "投机情绪极高（BTC相对纳指突破）"
        else:
            signal = "利多"
            score = 1
            summary = "投机情绪健康（BTC跑赢纳指）"
    elif btc_underperform:
        state = "跑输"
        signal = "利空"
        score = -1
        summary = "投机情绪低迷（BTC跑输纳指）"
    else:
        summary = "加密货币vs科技股中性"
        
    # Return full data for dashboard to handle filtering/normalization
    return {
        "chart": "BTC vs NDX",
        "name": "BTC",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "btc": last['BTC'],
            "ndx": last['NDX'],
            "rel_str": last['Rel_Str'],
            "sma50": last['SMA_50'],
            "sma200": last['SMA_200'],
            "hh120": last['HH_120']
        },
        "plot_data": combined[['BTC', 'NDX']]
    }

def analyze_macro_metric(df, name, freq='M'):
    """
    Generic analysis for macro economic metrics (GDP, CPI, PMI, etc.)
    freq: 'M' (Monthly), 'Q' (Quarterly), 'D' (Daily)
    """
    if df is None or df.empty:
        return None
        
    df = df.copy()
    
    # Calculate YoY Change
    # If freq is monthly, lookback 12. Quarterly, 4. Daily, 252.
    if freq == 'M':
        window = 12
    elif freq == 'Q':
        window = 4
    elif freq == 'D':
        window = 252
    else:
        window = 1
        
    # Some series are already percent change (e.g. GDP Growth).
    # Some are indices (e.g. CPI, IndPro).
    # We need to know if we should calculate % change or just level change.
    # For simplicity, we'll calculate YoY % change for everything unless specified.
    # Actually, let's just calculate YoY change of the value itself.
    
    current_value = df['Close'].iloc[-1]
    prev_value = df['Close'].iloc[-window] if len(df) > window else df['Close'].iloc[0]
    
    # YoY Change (Absolute diff or Percent?)
    # Usually for Rates (Unemployment, Fed Funds), we look at absolute basis point change.
    # For Indices (CPI, GDP, IndPro), we look at % change.
    
    is_rate = name in ['Unemployment', 'Fed_Funds', 'US10Y', 'US2Y', 'ECB_Rate']
    is_already_percent = name in ['GDP_Growth', 'CPI', 'PPI', 'Core_CPI'] # Some might be indices though. FRED CPIAUCSL is Index.
    
    # FRED Specifics:
    # CPIAUCSL is Index -> Need % Change
    # GDP (A191RL1Q225SBEA) is "Percent Change" already.
    # UNRATE is Percent.
    
    if name in ['GDP_Growth']:
        # It's already QoQ or YoY growth rate.
        yoy_change = current_value - prev_value # Change in growth rate? Or just show the rate?
        # Usually we just want to show the current rate and if it's up or down from last period.
        change_label = "Change"
        value_fmt = "{:.2f}%"
    elif name in ['CPI', 'Core_CPI', 'PPI', 'Industrial_Production', 'Nonfarm_Payrolls', 'Hourly_Earnings']:
        # These are Indices or Levels (Payrolls). Need % Change for Inflation/Earnings.
        # Payrolls: usually we look at Monthly Change (NFP number). But here we have Total Level.
        # So NFP Change = Current - Prev Month.
        if name == 'Nonfarm_Payrolls':
            # Monthly Change (in Thousands)
            monthly_change = df['Close'].diff().iloc[-1]
            current_value = monthly_change # Show the change as the headline number
            prev_monthly_change = df['Close'].diff().iloc[-2]
            yoy_change = current_value - prev_monthly_change # Change in the monthly addition
            value_fmt = "{:+.0f}k"
        else:
            # YoY % Change
            yoy_change = ((current_value / prev_value) - 1) * 100
            value_fmt = "{:.2f}%"
            # For CPI Index, the YoY change IS the inflation rate.
            # So if we display Current Value, it's just the Index (e.g. 300). Not useful.
            # We want to display the calculated YoY % as the headline.
            if name in ['CPI', 'Core_CPI', 'PPI']:
                current_value = yoy_change # The "Inflation Rate"
                # And change is diff from last month's YoY rate?
                prev_yoy = ((df['Close'].iloc[-2] / df['Close'].iloc[-(window+1)]) - 1) * 100 if len(df) > window+1 else 0
                yoy_change = current_value - prev_yoy # Momentum of inflation
    else:
        # Rates or Prices (Oil, Gold, DXY)
        yoy_change = current_value - prev_value
        value_fmt = "{:.2f}"
        
    # Trend
    sma_short = calculate_sma(df['Close'], window=3 if freq!='D' else 50).iloc[-1]
    sma_long = calculate_sma(df['Close'], window=12 if freq!='D' else 200).iloc[-1]
    
    trend = "Up" if sma_short > sma_long else "Down"
    
    return {
        "name": name,
        "current": current_value,
        "change": yoy_change,
        "trend": trend,
        "fmt": value_fmt,
        "plot_data": df['Close']
    }

def aggregate_signals(results):
    total_score = sum(r['score'] for r in results)
    
    env = "中性 (Neutral)"
    if total_score >= 3:
        env = "风险偏好 (Risk On)"
    elif 1 <= total_score <= 2:
        env = "中性 (Neutral)"
    elif total_score <= -2:
        env = "避险 (Risk Off)"
    # else neutral (e.g. -1, 0) - wait, spec says -1 to 2 is Neutral.
    # Logic check:
    # >= 3: Risk On
    # -1 to 2: Neutral
    # <= -2: Risk Off
    # My logic:
    # >= 3: Risk On
    # 1 <= score <= 2: Neutral (This is incomplete!)
    # score <= -2: Risk Off
    # What about 0, -1? They fall through to "env = NEUTRAL" default?
    # Yes, default is NEUTRAL. So -1, 0 cover it.
    
    return {
        "total_score": total_score,
        "environment": env
    }
