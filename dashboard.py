import streamlit as st
import pandas as pd
import analysis
import data
import altair as alt

# --- Configuration ---
st.set_page_config(page_title="Macro Dashboard", layout="wide")

# --- Metric Descriptions ---
METRIC_HELP = {
    "US10Y": {
        "source": "FRED (DGS10) - 每日更新",
        "meaning": "全球资产定价之锚。无风险利率基准，上涨通常压制风险资产估值，下跌则利好。"
    },
    "Real_Yield": {
        "source": "10年美债收益率 - 10年通胀保值债券(TIPS)收益率",
        "meaning": "实际资金成本。反映扣除通胀预期后的真实利率，过高会抑制经济活动和资产价格。"
    },
    "DXY": {
        "source": "ICE美元指数期货 / FRED",
        "meaning": "衡量美元对一篮子货币（欧元、日元等）的强弱。美元走强通常意味着全球流动性收紧，利空非美资产。"
    },
    "NASDAQ": {
        "source": "纳斯达克100指数 / 标普500指数",
        "meaning": "科技成长股相对大盘的表现。向上代表市场风险偏好上升（Risk-on），向下代表防御心态（Risk-off）。"
    },
    "BTC": {
        "source": "比特币 / 纳斯达克100指数",
        "meaning": "加密资产相对科技股的独立强度。跑赢纳指代表加密市场具有内生上涨动能。"
    },
    "GDP_Growth": {
        "source": "美国经济分析局 (BEA)",
        "meaning": "国内生产总值季度环比折年率。衡量经济增长的最核心指标。"
    },
    "China_GDP": {
        "source": "中国国家统计局 (NBS)",
        "meaning": "国内生产总值季度同比增速。衡量中国经济增长状况。"
    },
    "ISM_PMI": {
        "source": "ISM (供应管理协会)",
        "meaning": "制造业采购经理人指数。>50代表扩张，<50代表收缩。是经济周期的领先指标。"
    },
    "Industrial_Production": {
        "source": "美联储 (FED)",
        "meaning": "工业产出指数。衡量制造业、矿业和公用事业的实际产出，反映实体经济供给端状况。"
    },
    "CPI": {
        "source": "美国劳工部 (BLS)",
        "meaning": "消费者价格指数同比增速。衡量一篮子消费品和服务的价格变化，是通胀的核心指标。"
    },
    "Core_CPI": {
        "source": "美国劳工部 (BLS)",
        "meaning": "剔除食品和能源后的CPI。更准确反映长期通胀趋势，是美联储决策的关键依据。"
    },
    "PPI": {
        "source": "美国劳工部 (BLS)",
        "meaning": "生产者价格指数。衡量企业端的出厂价格变化，通常会传导至CPI。"
    },
    "Unemployment": {
        "source": "美国劳工部 (BLS)",
        "meaning": "失业率。衡量劳动力市场的闲置程度，低失业率通常对应经济过热和加息预期。"
    },
    "Non_Farm": {
        "source": "美国劳工部 (BLS)",
        "meaning": "非农就业人数变化。美国经济最重要的月度就业指标，直接影响美联储加息/降息预期。"
    },
    "Hourly_Earnings": {
        "source": "美国劳工部 (BLS)",
        "meaning": "平均时薪同比增速。衡量工资通胀压力，若过高可能导致'工资-通胀'螺旋。"
    },
    "Fed_Funds": {
        "source": "美联储 (FED)",
        "meaning": "联邦基金有效利率。美联储的政策目标利率，直接决定全社会的资金成本。"
    },
    "Real_Rate_Spread": {
        "source": "联邦基金利率 - CPI同比",
        "meaning": "政策利率与通胀的差值。正值代表政策紧缩（利率>通胀），负值代表政策宽松。"
    },
    "Yield_Curve": {
        "source": "10年期 - 2年期美债收益率",
        "meaning": "收益率曲线斜率。倒挂（负值）是历史上最准确的经济衰退预警信号。"
    },
    "High_Yield_Spread": {
        "source": "ICE BofA US High Yield Index OAS",
        "meaning": "高收益债信用利差。反映企业违约风险和市场恐慌情绪，利差飙升通常对应危机时刻。"
    },
    "SP500": {
        "source": "标准普尔500指数",
        "meaning": "美国大盘股指数。代表美国股市的整体表现和投资者信心。"
    },
    "VIX": {
        "source": "CBOE (芝加哥期权交易所)",
        "meaning": "恐慌指数。基于期权价格计算的市场预期波动率，数值越高代表市场越恐慌。"
    },
    "Consumer_Sentiment": {
        "source": "密歇根大学",
        "meaning": "消费者信心指数。反映消费者对经济前景的乐观程度，直接影响未来的消费支出。"
    },
    "Oil": {
        "source": "WTI原油期货",
        "meaning": "原油价格。能源成本的核心，也是通胀的重要输入端。"
    },
    "Gold": {
        "source": "COMEX黄金期货 (GC=F)",
        "meaning": "黄金期货价格。传统的避险资产和抗通胀资产，通常与实际利率负相关。"
    },
    "USD_CNY": {
        "source": "美元兑人民币汇率",
        "meaning": "1美元兑换人民币的数量。反映中美经济相对强弱和资金流向。"
    },
    "SSE": {
        "source": "上海证券交易所综合指数",
        "meaning": "中国A股市场的核心基准指数，反映中国股市整体表现。"
    }
}

# Top Layout: Header + Calendar
col_h, col_c = st.columns([3, 1])
with col_h:
    st.title("宏观 Dashboard")
    st.markdown("追踪宏观经济指标以确定当前市场风险环境。")

with col_c:
    st.markdown("""
    <style>
    .calendar-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 5px solid #ff4b4b;
        height: 100%;
        min-height: 150px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .calendar-title {
        font-weight: bold;
        font-size: 1.2rem;
        margin-bottom: 0.5rem;
        color: #31333F;
    }
    .calendar-item {
        font-size: 1rem;
        color: #31333F;
        margin-bottom: 0.2rem;
    }
    </style>
    <div class="calendar-card">
        <div class="calendar-title">📅 经济日历 (本周重点)</div>
        <div class="calendar-item"><strong>周三:</strong> CPI 通胀数据</div>
        <div class="calendar-item"><strong>周四:</strong> 初请失业金人数</div>
        <div class="calendar-item"><strong>周五:</strong> PPI / 密歇根消费者信心</div>
    </div>
    """, unsafe_allow_html=True)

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

    st.subheader("核心指标信号")
    st.markdown("""
    | 图表 | 利好 (+1) | 利空 (-1) |
    | :--- | :--- | :--- |
    | **10年美债** | 趋势向下 | 趋势向上 |
    | **实际利率**| 下降 | 上升 (>1.5% = -2) |
    | **美元DXY** | 弱势 | 强势 |
    | **纳指** | >200线 & >标普 | <200线 |
    | **BTC/纳指** | 跑赢 | 跑输 |
    """)
    
    st.divider()
    st.header("⚙️ 设置")
    selected_region = st.selectbox("🌍 区域选择", ["🇺🇸 美国 (United States)", "🇨🇳 中国 (China)"])
    selected_tf = st.selectbox("📅 时间范围", ["1个月", "3个月", "6个月", "1年", "3年", "5年", "全部"], index=3)


if st.button("刷新数据"):
    with st.spinner('正在从 FRED 和 Yahoo Finance 获取全量宏观数据...'):
        try:
            # Fetch Data
            # Note: get_all_data now returns (data_store, {})
            data_store, _ = data.get_all_data()
            
            # Check for critical missing data
            missing = []
            # We can be lenient with some, but need core ones
            required = ['US10Y', 'T10YIE', 'DXY', 'NASDAQ100', 'BTC']
            for t in required:
                if t not in data_store or data_store[t].empty:
                    missing.append(t)
            
            if missing:
                st.error(f"核心数据缺失: {', '.join(missing)}")
            else:
                # --- Core Analysis (Existing) ---
                r1 = analysis.analyze_us10y(data_store.get('US10Y'))
                r2 = analysis.analyze_real_yield(data_store.get('US10Y'), data_store.get('T10YIE'))
                r3 = analysis.analyze_dxy(
                    data_store.get('DXY'),
                    data_store.get('USD_EUR'),
                    data_store.get('USD_JPY'),
                    data_store.get('USD_GBP'),
                    data_store.get('USD_CNY')
                )
                r4 = analysis.analyze_nasdaq(data_store.get('NASDAQ100'), data_store.get('SP500'))
                r5 = analysis.analyze_btc(data_store.get('BTC'), data_store.get('NASDAQ100'))
                
                # Aggregate
                results = [r1, r2, r3, r4, r5]
                agg = analysis.aggregate_signals(results)
                
                # --- Display Header Section (Summary) ---
                
                # Generate Summary Text
                summary_text = f"""
**当前市场总结**:
宏观环境整体呈现 **{agg['environment']}** 特征 (总分: {agg['total_score']})。
- **利率**: 10年美债收益率 ({r1['values']['close']:.2f}%) 处于 **{r1['trend']}** 趋势。实际利率 **{r2['state']}**。
- **汇率**: {r3['summary']}，显示流动性 **{r3['state']}**。
- **风险**: {r4['summary']}。{r5['summary']}。
"""
                
                h_col1, h_col2 = st.columns([1, 2])
                with h_col1:
                    st.header(f"宏观环境: {agg['environment']}")
                    score_breakdown = f"美债({r1['score']}) + 实债({r2['score']}) + 美元({r3['score']}) + 纳指({r4['score']}) + BTC({r5['score']})"
                    st.metric("宏观总分", agg['total_score'], help=f"分项明细: {score_breakdown}")
                    st.caption(f"分项明细: {score_breakdown}")
                with h_col2:
                    st.info(summary_text, icon="📝")
                
                st.divider()
                
                # --- Dashboard Layout (Merged) ---
                
                # Time Frame Map
                tf_map = {
                    "1个月": 30, "3个月": 90, "6个月": 180, 
                    "1年": 365, "3年": 365*3, "5年": 365*5, "全部": 99999
                }
                days_lookback = tf_map[selected_tf]
                
                # Helper to display a metric card
                def metric_card(title, res, format_str="{:.2f}"):
                    if not res: return
                    val = res['current']
                    delta = res['change']
                    name = res.get('name')
                    
                    # Look up help text
                    help_content = None
                    if name in METRIC_HELP:
                         info = METRIC_HELP[name]
                         help_content = f"**来源**: {info['source']}\n\n**含义**: {info['meaning']}"
                    
                    # Force normal color: Green for Up (Positive), Red for Down (Negative)
                    delta_color = "normal"
                    
                    # Vertical Layout for alignment
                    # 1. Metric
                    st.metric(
                        label=title,
                        value=res['fmt'].format(val),
                        delta=f"{delta:.2f}",
                        delta_color=delta_color,
                        help=help_content
                    )
                    
                    # 2. Chart
                    if 'plot_data' in res:
                        plot_df = res['plot_data']
                        # Filter by date
                        if not plot_df.empty:
                            cutoff = plot_df.index[-1] - pd.Timedelta(days=days_lookback)
                            chart_data = plot_df[plot_df.index > cutoff]
                            
                            # Create Altair chart
                            chart_df = chart_data.reset_index()
                            chart_df.columns = ['Date', 'Value']
                            
                            # Dynamic domain
                            y_min = chart_df['Value'].min()
                            y_max = chart_df['Value'].max()
                            if pd.notnull(y_min) and pd.notnull(y_max):
                                padding = (y_max - y_min) * 0.1 if y_max != y_min else 0.1
                                domain = [y_min - padding, y_max + padding]
                            else:
                                domain = [0, 1]

                            c = alt.Chart(chart_df).mark_line(strokeWidth=2).encode(
                                x=alt.X('Date:T', axis=alt.Axis(format='%y-%m', title=None, tickCount=5)),
                                y=alt.Y('Value:Q', scale=alt.Scale(domain=domain), axis=alt.Axis(title=None)),
                                tooltip=[
                                    alt.Tooltip('Date', format='%Y-%m-%d'),
                                    alt.Tooltip('Value', format=',.2f')
                                ]
                            ).properties(
                                height=200,  # Fixed Height for Alignment
                                width='container'
                            )
                            st.altair_chart(c, use_container_width=True)

                # Region Switch Logic
                is_china = "China" in selected_region

                # --- 1. Core Overview ---
                st.subheader("📊 核心概览 (Core Overview)")
                
                # Row 1: Core Rates & Currency
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    info = METRIC_HELP.get('US10Y', {'source': '', 'meaning': ''})
                    help_text = f"**来源**: {info['source']}\n\n**含义**: {info['meaning']}"
                    st.markdown("**1. 美债10年收益率**", help=help_text)
                    st.caption(f"📝 {r1['summary']}")
                    st.metric("当前值", f"{r1['values']['close']:.2f}%")
                    st.write(f"趋势: **{r1['trend']}**")
                    # Explicit chart for US10Y (keeping original large one or switching to sparkline? Original was st.line_chart)
                    # Let's use the new metric_card style logic but larger if needed.
                    # Actually, r1['plot_data'] is the full series. 
                    # Let's just use metric_card for consistency? 
                    # But r1 has extra text.
                    # I will reproduce the chart logic here for specific core charts to match style
                    
                    chart_df = r1['plot_data'].reset_index()
                    chart_df.columns = ['Date', 'Value']
                    c = alt.Chart(chart_df).mark_line().encode(
                        x='Date:T',
                        y=alt.Y('Value:Q', scale=alt.Scale(zero=False)),
                        tooltip=['Date', 'Value']
                    ).properties(height=150)
                    st.altair_chart(c, use_container_width=True)

                with col2:
                    info = METRIC_HELP.get('Real_Yield', {'source': '', 'meaning': ''})
                    help_text = f"**来源**: {info['source']}\n\n**含义**: {info['meaning']}"
                    st.markdown("**2. 实际利率**", help=help_text)
                    st.caption(f"📝 {r2['summary']}")
                    st.metric("当前值", f"{r2['values']['real_yield']:.2f}%")
                    st.write(f"状态: **{r2['state']}**")
                    
                    chart_df = r2['plot_data'].reset_index()
                    chart_df.columns = ['Date', 'Value']
                    c = alt.Chart(chart_df).mark_line().encode(
                        x='Date:T',
                        y=alt.Y('Value:Q', scale=alt.Scale(zero=False)),
                        tooltip=['Date', 'Value']
                    ).properties(height=150)
                    st.altair_chart(c, use_container_width=True)

                with col3:
                    info = METRIC_HELP.get('DXY', {'source': '', 'meaning': ''})
                    help_text = f"**来源**: {info['source']}\n\n**含义**: {info['meaning']}"
                    st.markdown("**3. 主要货币指数 (DXY)**", help=help_text)
                    st.caption(f"📝 {r3['summary']}")
                    st.metric("当前值", f"{r3['values']['close']:.2f}")
                    st.write(f"状态: **{r3['state']}**")
                    
                    # Custom Altair Chart for Comparison
                    df_comp = r3['plot_data']
                    if not df_comp.empty:
                        # Filter by time frame
                        cutoff = df_comp.index[-1] - pd.Timedelta(days=days_lookback)
                        df_comp = df_comp[df_comp.index > cutoff].copy()
                        
                        if not df_comp.empty:
                            # Normalize
                            df_comp = df_comp / df_comp.iloc[0] * 100
                            
                            # Prepare for Altair
                            df_comp = df_comp.reset_index()
                            # Rename first column to Date if needed, assuming index is date
                            df_comp.columns = ['Date'] + list(df_comp.columns[1:])
                            
                            df_long = df_comp.melt('Date', var_name='Currency', value_name='Rebased Value')
                            
                            chart = alt.Chart(df_long).mark_line().encode(
                                x='Date:T',
                                y=alt.Y('Rebased Value:Q', scale=alt.Scale(zero=False), title='Relative Strength (Start=100)'),
                                color='Currency:N',
                                tooltip=['Date', 'Currency', alt.Tooltip('Rebased Value', format='.2f')]
                            ).properties(
                                height=350 # Square-ish
                            ).interactive()
                            
                            st.altair_chart(chart, use_container_width=True)
                
                # Row 2: Equity & Crypto & Risk (VIX moved here for 3-col layout)
                col4, col5, col6 = st.columns(3)
                with col4:
                    info = METRIC_HELP.get('NASDAQ', {'source': '', 'meaning': ''})
                    help_text = f"**来源**: {info['source']}\n\n**含义**: {info['meaning']}"
                    st.markdown("**4. 纳指 vs 标普**", help=help_text)
                    st.caption(f"📝 {r4['summary']}")
                    st.metric("NDX", f"{r4['values']['ndx']:.2f}")
                    st.write(f"状态: **{r4['state']}**")
                    
                    # Custom Altair Chart for Comparison
                    df_comp = r4['plot_data']
                    if not df_comp.empty:
                        # Filter by time frame
                        cutoff = df_comp.index[-1] - pd.Timedelta(days=days_lookback)
                        df_comp = df_comp[df_comp.index > cutoff].copy()
                        
                        if not df_comp.empty:
                            # Normalize
                            df_comp = df_comp / df_comp.iloc[0] * 100
                            
                            # Prepare for Altair
                            df_comp = df_comp.reset_index()
                            # Rename first column to Date if needed, assuming index is date
                            df_comp.columns = ['Date'] + list(df_comp.columns[1:])
                            
                            df_long = df_comp.melt('Date', var_name='Index', value_name='Rebased Value')
                            
                            chart = alt.Chart(df_long).mark_line().encode(
                                x='Date:T',
                                y=alt.Y('Rebased Value:Q', scale=alt.Scale(zero=False), title='Rebased (Start=100)'),
                                color='Index:N',
                                tooltip=['Date', 'Index', alt.Tooltip('Rebased Value', format='.2f')]
                            ).properties(
                                height=350 # Square-ish
                            ).interactive()
                            
                            st.altair_chart(chart, use_container_width=True)
                    
                with col5:
                    info = METRIC_HELP.get('BTC', {'source': '', 'meaning': ''})
                    help_text = f"**来源**: {info['source']}\n\n**含义**: {info['meaning']}"
                    st.markdown("**5. BTC vs 纳指**", help=help_text)
                    st.caption(f"📝 {r5['summary']}")
                    st.metric("BTC", f"{r5['values']['btc']:.2f}")
                    st.write(f"状态: **{r5['state']}**")
                    
                    # Custom Altair Chart
                    df_comp = r5['plot_data']
                    if not df_comp.empty:
                         # Filter by time frame
                        cutoff = df_comp.index[-1] - pd.Timedelta(days=days_lookback)
                        df_comp = df_comp[df_comp.index > cutoff].copy()
                        
                        if not df_comp.empty:
                            # Normalize
                            df_comp = df_comp / df_comp.iloc[0] * 100
                            
                            # Prepare for Altair
                            df_comp = df_comp.reset_index()
                            # Rename first column to Date if needed, assuming index is date
                            df_comp.columns = ['Date'] + list(df_comp.columns[1:])
                            
                            df_long = df_comp.melt('Date', var_name='Asset', value_name='Rebased Value')
                            
                            chart = alt.Chart(df_long).mark_line().encode(
                                x=alt.X('Date:T', axis=alt.Axis(format='%y-%m', title=None, tickCount=5)),
                                y=alt.Y('Rebased Value:Q', scale=alt.Scale(zero=False), title='Rel (100)'),
                                color='Asset:N',
                                tooltip=['Date', 'Asset', alt.Tooltip('Rebased Value', format='.2f')]
                            ).properties(
                                height=200 # Fixed Height
                            ).interactive()
                            st.altair_chart(chart, use_container_width=True)
                            
                with col6:
                    # Move VIX here to balance layout
                    res = analysis.analyze_macro_metric(data_store.get('VIX'), 'VIX', freq='D')
                    metric_card("恐慌指数 (VIX)", res)

                # Row 3: Key Ratios
                st.subheader("🔑 关键比率 (Key Ratios)", help="""
**1. 实际利率差 (Real Rate Spread)**: 
联邦基金利率减去CPI同比通胀率。
- **含义**: 反映货币政策的实际紧缩程度。
- **解读**: 正值表示实际利率为正，政策偏紧（抑制通胀）；负值表示实际利率为负，政策偏松（刺激经济）。

**2. 收益率曲线 (Yield Curve 10Y-2Y)**: 
10年期国债收益率减去2年期国债收益率。
- **含义**: 反映市场对未来经济增长和通胀的预期。
- **解读**: 正常情况下为正（曲线向上倾斜）；若出现负值（倒挂），通常被视为经济衰退的强烈预警信号。

**3. 高收益债信用利差 (High Yield Spread)**:
高收益债券收益率减去同期限国债收益率。
- **含义**: 衡量市场对企业违约风险的定价。
- **解读**: 利差扩大代表风险厌恶上升（信贷紧缩）；利差收窄代表风险偏好上升（信贷宽松）。
""")
                k_col1, k_col2, k_col3 = st.columns(3)
                with k_col1:
                    # Inflation - Rate Spread
                    if 'CPI' in data_store and 'Fed_Funds' in data_store:
                         cpi = data_store['CPI']['Close']
                         # Calculate CPI YoY
                         cpi_yoy = ((cpi / cpi.shift(12)) - 1) * 100
                         ff = data_store['Fed_Funds']['Close']
                         
                         # Align dates
                         comb = pd.concat([cpi_yoy, ff], axis=1).dropna()
                         comb.columns = ['CPI_YoY', 'FF']
                         comb['Spread'] = comb['FF'] - comb['CPI_YoY'] 
                         
                         # Prepare DataFrame with 'Close' column for analysis
                         spread_df = comb[['Spread']].rename(columns={'Spread': 'Close'})
                         
                         res_ratio = analysis.analyze_macro_metric(spread_df, 'Real_Rate_Spread', freq='M')
                         metric_card("实际利率差 (联邦基金利率 - CPI)", res_ratio)
                         
                with k_col2:
                    # Yield Curve
                    res = analysis.analyze_macro_metric(data_store.get('T10Y2Y'), 'Yield_Curve', freq='D')
                    metric_card("收益率曲线 (10Y - 2Y)", res)
                
                with k_col3:
                    # High Yield Spread
                    res = analysis.analyze_macro_metric(data_store.get('High_Yield_Spread'), 'High_Yield_Spread', freq='D')
                    metric_card("高收益债信用利差 (HY Spread)", res)

                st.divider()

                # --- 2. Economic Growth ---
                st.subheader("📈 经济增长 (Growth)")
                g_col1, g_col2, g_col3 = st.columns(3)
                with g_col1:
                    key = 'China_GDP' if is_china else 'GDP_Growth'
                    title = f"GDP 增长率 ({'中国' if is_china else '美国'})"
                    if key not in data_store and is_china:
                         st.info("中国GDP数据暂缺")
                    else:
                         res = analysis.analyze_macro_metric(data_store.get(key), key, freq='Q')
                         metric_card(title, res)
                with g_col2:
                    if is_china:
                         st.info("中国PMI数据暂缺")
                    else:
                         res = analysis.analyze_macro_metric(data_store.get('ISM_PMI'), 'ISM_PMI', freq='M')
                         metric_card("制造业 PMI (ISM)", res)
                with g_col3:
                    if is_china:
                         st.info("中国工业产出数据暂缺")
                    else:
                         res = analysis.analyze_macro_metric(data_store.get('Industrial_Production'), 'Industrial_Production', freq='M')
                         metric_card("工业生产指数", res)
                    
                st.divider()

                # --- 3. Inflation ---
                st.subheader("🏷️ 通胀指标 (Inflation)")
                i_col1, i_col2, i_col3 = st.columns(3)
                with i_col1:
                    key = 'China_CPI' if is_china else 'CPI'
                    title = f"CPI 通胀率 ({'中国' if is_china else '美国'})"
                    res = analysis.analyze_macro_metric(data_store.get(key), key, freq='M')
                    metric_card(title, res)
                with i_col2:
                    if is_china:
                         st.info("中国核心CPI数据暂缺")
                    else:
                         res = analysis.analyze_macro_metric(data_store.get('Core_CPI'), 'Core_CPI', freq='M')
                         metric_card("核心 CPI (同比)", res)
                with i_col3:
                    if is_china:
                         st.info("中国PPI数据暂缺")
                    else:
                         res = analysis.analyze_macro_metric(data_store.get('PPI'), 'PPI', freq='M')
                         metric_card("PPI 生产价格指数 (同比)", res)

                st.divider()

                # --- 4. Labor Market ---
                st.subheader("👷 就业市场 (Labor)")
                if is_china:
                    st.info("中国就业市场高频数据暂缺 (FRED覆盖有限)")
                else:
                    l_col1, l_col2, l_col3 = st.columns(3)
                    with l_col1:
                        res = analysis.analyze_macro_metric(data_store.get('Unemployment'), 'Unemployment', freq='M')
                        metric_card("失业率", res)
                    with l_col2:
                        res = analysis.analyze_macro_metric(data_store.get('Nonfarm_Payrolls'), 'Nonfarm_Payrolls', freq='M')
                        metric_card("非农就业人数变化 (月度)", res)
                    with l_col3:
                        res = analysis.analyze_macro_metric(data_store.get('Hourly_Earnings'), 'Hourly_Earnings', freq='M')
                        metric_card("平均时薪增长率 (同比)", res)

                st.divider()

                # --- 5. Monetary Policy ---
                st.subheader("🏦 货币政策 (Monetary)")
                m_col1, m_col2, m_col3 = st.columns(3)
                with m_col1:
                    if is_china:
                        st.info("中国基准利率数据暂缺")
                    else:
                        res = analysis.analyze_macro_metric(data_store.get('Fed_Funds'), 'Fed_Funds', freq='D')
                        metric_card("联邦基金利率", res)
                with m_col2:
                    res = analysis.analyze_macro_metric(data_store.get('US10Y'), 'US10Y', freq='D')
                    metric_card("10年期国债收益率 (US)", res)
                with m_col3:
                    res = analysis.analyze_macro_metric(data_store.get('T10Y2Y'), 'Yield_Curve', freq='D')
                    metric_card("10Y-2Y 美债利差", res)

                st.divider()

                # --- 6. Markets & Sentiment ---
                st.subheader("🌍 市场情绪 (Markets)")
                mk_col1, mk_col2, mk_col3 = st.columns(3)
                with mk_col1:
                    if is_china:
                         res = analysis.analyze_macro_metric(data_store.get('SSE'), 'SSE', freq='D')
                         metric_card("上证指数 (SSE)", res)
                    else:
                         res = analysis.analyze_macro_metric(data_store.get('SP500'), 'SP500', freq='D')
                         metric_card("S&P 500", res)
                with mk_col2:
                     if is_china:
                          st.info("中国消费者信心数据暂缺")
                     else:
                          res = analysis.analyze_macro_metric(data_store.get('Consumer_Sentiment'), 'Consumer_Sentiment', freq='M')
                          metric_card("密歇根消费者信心", res)
                with mk_col3:
                    # USD/CNY
                    res = analysis.analyze_macro_metric(data_store.get('USD_CNY'), 'USD_CNY', freq='D')
                    metric_card("美元/人民币 (USD/CNY)", res)
                
                st.write("") # Spacer
                mk_col4, mk_col5 = st.columns(2)
                with mk_col4:
                    res = analysis.analyze_macro_metric(data_store.get('Oil'), 'Oil', freq='D')
                    metric_card("原油 (WTI)", res)
                with mk_col5:
                    res = analysis.analyze_macro_metric(data_store.get('Gold'), 'Gold', freq='D')
                    metric_card("黄金 (Futures)", res)

        except Exception as e:
            import traceback
            traceback.print_exc()
            st.error(f"发生错误: {e}")
            # st.exception(e)

else:
    st.info("点击 '刷新数据' 获取最新全量分析。")
