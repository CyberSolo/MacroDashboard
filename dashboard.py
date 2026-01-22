import streamlit as st
import data
import analysis
import pandas as pd
import json

st.set_page_config(page_title="五图宏观仪表盘", layout="wide")

st.title("五图宏观仪表盘")
st.markdown("追踪宏观经济指标以确定当前市场风险环境。")

# Sidebar Legend
with st.sidebar:
    st.header("ℹ️ 说明")
    
    st.subheader("环境打分")
    st.markdown("""
    | 分数 | 环境 | 建议 |
    | :--- | :--- | :--- |
    | **≥ 3** | 🟢 **风险偏好** | 积极进攻 |
    | **-1~2** | 🟡 **中性** | 谨慎/对冲 |
    | **≤ -2** | 🔴 **避险** | 防守/现金 |
    """)

    st.subheader("图表信号")
    st.markdown("""
    | 图表 | 利好 (+1) | 利空 (-1) |
    | :--- | :--- | :--- |
    | **10年美债** | 趋势向下 | 趋势向上 |
    | **实际利率**| 下降 | 上升 (>1.5% = -2) |
    | **美元DXY** | 弱势 | 强势 |
    | **纳指** | >200线 & >标普 | <200线 |
    | **BTC/纳指** | 跑赢 | 跑输 |
    """)

if st.button("刷新数据"):
    with st.spinner('正在从 Yahoo Finance 和 FRED 获取数据...'):
        try:
            # Fetch Data
            market_data, fred_data = data.get_all_data()
            
            # Check for missing data
            missing = []
            required_market = ['^TNX', 'DX-Y.NYB', '^NDX', '^GSPC', 'BTC-USD']
            required_fred = ['T10YIE']
            
            for t in required_market:
                if t not in market_data or market_data[t].empty:
                    missing.append(t)
            for t in required_fred:
                if t not in fred_data or fred_data[t].empty:
                    missing.append(t)
            
            if missing:
                st.error(f"缺少数据: {', '.join(missing)}")
            else:
                # Run Analysis
                r1 = analysis.analyze_us10y(market_data['^TNX'])
                r2 = analysis.analyze_real_yield(market_data['^TNX'], fred_data['T10YIE'])
                r3 = analysis.analyze_dxy(market_data['DX-Y.NYB'])
                r4 = analysis.analyze_nasdaq(market_data['^NDX'], market_data['^GSPC'])
                r5 = analysis.analyze_btc(market_data['BTC-USD'], market_data['^NDX'])
                
                # Aggregate
                results = [r1, r2, r3, r4, r5]
                agg = analysis.aggregate_signals(results)
                
                # Display Summary
                st.header(f"宏观环境: {agg['environment']}")
                st.metric("总分", agg['total_score'])
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.subheader("1. 美债10年收益率")
                    st.caption(f"📝 {r1['summary']}")
                    st.write(f"趋势: **{r1['trend']}**")
                    st.write(f"信号: {r1['signal']}")
                    st.line_chart(market_data['^TNX']['Close'])

                with col2:
                    st.subheader("2. 实际收益率")
                    st.caption(f"📝 {r2['summary']}")
                    st.write(f"状态: **{r2['state']}**")
                    st.write(f"信号: {r2['signal']}")
                    # Plot Real Yield logic if possible, or just values
                    st.write(f"当前实际收益率: {r2['values']['real_yield']:.2f}%")

                with col3:
                    st.subheader("3. 美元指数 (DXY)")
                    st.caption(f"📝 {r3['summary']}")
                    st.write(f"状态: **{r3['state']}**")
                    st.write(f"信号: {r3['signal']}")
                    st.line_chart(market_data['DX-Y.NYB']['Close'])
                
                col4, col5 = st.columns(2)
                
                with col4:
                    st.subheader("4. 纳指 (风险代理)")
                    st.caption(f"📝 {r4['summary']}")
                    st.write(f"状态: **{r4['state']}**")
                    st.write(f"信号: {r4['signal']}")
                    st.line_chart(market_data['^NDX']['Close'])
                    
                with col5:
                    st.subheader("5. BTC vs 纳指 (相对强弱)")
                    st.caption(f"📝 {r5['summary']}")
                    st.write(f"状态: **{r5['state']}**")
                    st.write(f"信号: {r5['signal']}")
                    st.line_chart(market_data['BTC-USD']['Close'])

        except Exception as e:
            import traceback
            traceback.print_exc()
            st.error(f"发生错误: {e}")
            # st.exception(e)

else:
    st.info("点击 '刷新数据' 获取最新分析。")
