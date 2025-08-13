import streamlit as st
import pandas as pd
import plotly.express as px
from utils.sources import load_sample, fetch_otx, fetch_abuseipdb
from utils.defense import generate_defense
import os

# 页面配置
st.set_page_config(page_title="全球网络攻击监测与防御", layout="wide")
st.title("全球网络攻击监测与防御模拟平台（轻量版）")

# 侧边栏：数据源选择
st.sidebar.header("数据源设置")
data_source = st.sidebar.radio(
    "选择数据源",
    ["Sample (离线样例)", "OTX (API)", "AbuseIPDB (API)"]
)

# 加载数据
if data_source == "Sample (离线样例)":
    df = load_sample()
elif data_source == "OTX (API)":
    otx_key = st.sidebar.text_input("OTX API Key（可选）", type="password")
    df = fetch_otx(otx_key)
else:  # AbuseIPDB
    abuse_key = st.sidebar.text_input("AbuseIPDB API Key（可选）", type="password")
    df = fetch_abuseipdb(abuse_key)

# 检查数据是否为空
if df.empty:
    st.error("未加载到数据，请检查数据源或样例文件")
else:
    # 顶部KPI指标
    st.subheader("核心指标")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("总攻击事件", len(df))
    with col2:
        st.metric("涉及国家数", df["country"].nunique())
    with col3:
        st.metric("攻击类型数", df["attack_type"].nunique())
    with col4:
        st.metric("最新事件时间", df["timestamp"].max().strftime("%Y-%m-%d %H:%M"))

    # 攻击趋势折线图（按天）
    st.subheader("攻击趋势（按天）")
    df["date"] = df["timestamp"].dt.date  # 提取日期
    daily_trend = df.groupby("date").size().reset_index(name="count")
    fig_trend = px.line(daily_trend, x="date", y="count", title="每日攻击事件数量")
    st.plotly_chart(fig_trend, use_container_width=True)

    # 左侧：国家分布；右侧：攻击类型排名
    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("国家攻击分布")
        country_data = df["country"].value_counts().reset_index(name="count")
        country_data.columns = ["国家", "攻击次数"]
        fig_country = px.bar(country_data.head(10), x="国家", y="攻击次数", title="Top 10 攻击来源国家")
        st.plotly_chart(fig_country, use_container_width=True)

    with col_right:
        st.subheader("攻击类型排名")
        type_data = df["attack_type"].value_counts().reset_index(name="count")
        type_data.columns = ["攻击类型", "次数"]
        fig_type = px.bar(type_data.head(10), x="次数", y="攻击类型", orientation="h", title="Top 10 攻击类型")
        st.plotly_chart(fig_type, use_container_width=True)

    # 防御模拟
    st.subheader("防御策略生成")
    selected_ips = st.multiselect("选择攻击IP", df["ip"].unique())
    if selected_ips:
        selected_types = df[df["ip"].isin(selected_ips)]["attack_type"].unique()
        attack_type = ", ".join(selected_types) if selected_types else "未知类型"
        defense_strategy = generate_defense(attack_type, selected_ips)
        st.code(defense_strategy, language="markdown")

    # 导出报告
    if st.button("导出报告到 docs/auto_report.md"):
        report_content = f"# 网络攻击监测报告\n生成时间：{pd.Timestamp.now()}\n\n"
        report_content += f"## 核心指标\n- 总攻击事件：{len(df)}\n- 涉及国家数：{df['country'].nunique()}\n"
        report_content += f"- 攻击类型数：{df['attack_type'].nunique()}\n- 最新事件时间：{df['timestamp'].max()}\n\n"
        report_content += "## 攻击趋势\n（图表见应用界面）\n\n"
        report_content += "## 防御建议\n" + (defense_strategy if selected_ips else "未选择IP，无防御策略")
        
        os.makedirs("docs", exist_ok=True)
        with open("docs/auto_report.md", "w", encoding="utf-8") as f:
            f.write(report_content)
        st.success("报告已导出到 docs/auto_report.md")