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
        "trend": trend_state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "close": last['Close'],
            "sma50": last['SMA_50'],
            "sma200": last['SMA_200']
        }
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
    be = breakeven_df.rename(columns={'T10YIE': 'Breakeven'}) # T10YIE is the column name from FRED usually
    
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
        summary = "实际收益率高位上行（金融条件紧缩）"
    elif real_rate_falling:
        signal = "利多"
        score = 1
        summary = "实际收益率下降（金融条件宽松）"
    elif state == "上升":
        summary = "实际收益率上升（需警惕）"
    else:
        summary = "实际收益率中性"
    
    return {
        "chart": "US 10Y Real Yield",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "real_yield": last['Real_Yield'],
            "sma50": last['SMA_50'],
            "sma200": last['SMA_200']
        }
    }

def analyze_dxy(df):
    """
    Chart 3: US Dollar Index (DXY)
    """
    df = df.copy()
    close = df['Close']
    high = df['High']
    low = df['Low']
    
    # Indicators
    df['EMA_20'] = calculate_ema(close, 20)
    df['EMA_50'] = calculate_ema(close, 50)
    df['ADX'] = calculate_adx(high, low, close, 14)
    
    last = df.iloc[-1]
    
    dxy_strong = (last['EMA_20'] > last['EMA_50']) and (last['ADX'] > 20)
    dxy_weak = (last['EMA_20'] < last['EMA_50']) and (last['ADX'] > 20)
    dxy_range = last['ADX'] <= 20
    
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
    # else range
    
    return {
        "chart": "DXY",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "adx": last['ADX'],
            "ema20": last['EMA_20'],
            "ema50": last['EMA_50']
        }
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
        
    return {
        "chart": "NASDAQ",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "ndx": last['NDX'],
            "sma200_ndx": last['SMA_200_NDX'],
            "rs": last['RS'],
            "sma50_rs": last['SMA_50_RS'],
            "sma200_rs": last['SMA_200_RS']
        }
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
        
    return {
        "chart": "BTC vs NDX",
        "state": state,
        "signal": signal,
        "score": score,
        "summary": summary,
        "values": {
            "rel_str": last['Rel_Str'],
            "sma50": last['SMA_50'],
            "sma200": last['SMA_200'],
            "hh120": last['HH_120']
        }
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
