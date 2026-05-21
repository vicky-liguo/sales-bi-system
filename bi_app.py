import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import os

st.set_page_config(page_title="销量BI系统", layout="wide")

MONTHLY_TARGET = 371628

@st.cache_data
def load_data():
    excel_path = "销量数据BI测试 - 副本.xlsx"
    if not os.path.exists(excel_path):
        st.error(f"文件不存在: {excel_path}")
        return None
    
    try:
        df = pd.read_excel(excel_path)
        if '日期' in df.columns:
            df['日期'] = pd.to_datetime(df['日期'])
        return df
    except Exception as e:
        st.error(f"读取文件失败: {e}")
        return None

def get_latest_data_date(df):
    latest_date = df['日期'].max().date()
    return latest_date

def get_data_by_date(df, target_date):
    return df[df['日期'].dt.date == target_date]

def get_recent_days_data(df, days):
    end_date = df['日期'].max().date()
    start_date = end_date - timedelta(days=days-1)
    mask = (df['日期'].dt.date >= start_date) & (df['日期'].dt.date <= end_date)
    return df[mask]

def get_month_data(df, latest_date):
    month_start = latest_date.replace(day=1)
    mask = (df['日期'].dt.date >= month_start) & (df['日期'].dt.date <= latest_date)
    return df[mask]

def get_month_progress(latest_date):
    days_in_month = (latest_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    return (latest_date.day / days_in_month.day) * 100

def get_quarter_progress(latest_date):
    quarter = (latest_date.month - 1) // 3 + 1
    quarter_start = datetime(latest_date.year, (quarter - 1) * 3 + 1, 1).date()
    quarter_end = (datetime(latest_date.year, quarter * 3 + 1, 1) - timedelta(days=1)).date()
    total_days = (quarter_end - quarter_start).days + 1
    days_passed = (latest_date - quarter_start).days + 1
    return (days_passed / total_days) * 100

def get_year_progress(latest_date):
    is_leap = latest_date.year % 4 == 0 and (latest_date.year % 400 == 0 or latest_date.year % 100 != 0)
    total_days = 366 if is_leap else 365
    days_passed = latest_date.timetuple().tm_yday
    return (days_passed / total_days) * 100

def auto_analysis(df):
    latest_date = get_latest_data_date(df)
    latest_date_str = latest_date.strftime("%Y/%m/%d")
    prev_date = latest_date - timedelta(days=1)
    
    month_data = get_month_data(df, latest_date)
    month_sales = month_data['销量'].sum()
    
    days_in_month = (latest_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    days_remaining = days_in_month.day - latest_date.day
    
    daily_avg = month_sales / latest_date.day
    month_estimate = daily_avg * days_in_month.day
    
    month_completion = (month_sales / MONTHLY_TARGET) * 100
    estimated_completion = (month_estimate / MONTHLY_TARGET) * 100
    
    daily_target = MONTHLY_TARGET / days_in_month.day
    remaining_target = MONTHLY_TARGET - month_sales
    remaining_daily_target = remaining_target / days_remaining if days_remaining > 0 else 0
    
    prev_month_data = get_month_data(df, prev_date)
    prev_month_sales = prev_month_data['销量'].sum()
    prev_month_completion = (prev_month_sales / MONTHLY_TARGET) * 100
    
    time_progress = get_month_progress(latest_date)
    progress_diff = month_completion - time_progress
    
    insights = []
    
    insights.append(f"## 📊 运营数据简要分析（截至 {latest_date_str}）")
    insights.append("")
    insights.append("### 一、整体经营概况")
    insights.append("")
    insights.append(f"截至 {latest_date.month}月{latest_date.day}日，当月累计销量 **{month_sales:,.0f}**，目标销量 **{MONTHLY_TARGET:,.0f}**，累计完成率为 **{month_completion:.2f}%**，")
    
    if month_completion > prev_month_completion:
        improvement = month_completion - prev_month_completion
        insights.append(f"较昨日（{prev_month_completion:.2f}%）提升 **{improvement:.2f}个百分点**，延续稳步增长趋势。")
    else:
        decline = prev_month_completion - month_completion
        insights.append(f"较昨日（{prev_month_completion:.2f}%）下降 **{decline:.2f}个百分点**，需关注变化趋势。")
    
    if month_completion < time_progress:
        insights.append(f"但当前仍低于 **{time_progress:.2f}%** 的时间进度，月度进度差扩大至 **{progress_diff:.2f}个百分点**，整体仍明显落后于计划节奏。")
    else:
        insights.append(f"已超过 **{time_progress:.2f}%** 的时间进度，进度差为 **{progress_diff:.2f}个百分点**，表现良好。")
    
    insights.append("")
    insights.append("| 指标 | 数值 |")
    insights.append("|------|------|")
    insights.append(f"| 当月目标销量 | {MONTHLY_TARGET:,.0f} |")
    insights.append(f"| 当月累计销量 | {month_sales:,.0f} |")
    insights.append(f"| 当月预计完成销量 | {month_estimate:,.0f} |")
    insights.append(f"| 预计完成率 | {estimated_completion:.2f}% |")
    insights.append(f"| 剩余日均目标 | {remaining_daily_target:,.0f} |")
    insights.append("")
    
    if month_completion > prev_month_completion:
        insights.append(f"虽然预计完成率较昨日提升，但剩余日均目标为 **{remaining_daily_target:,.0f}**，后续追赶压力仍需关注。")
    else:
        insights.append(f"预计完成率有所回落，剩余日均目标为 **{remaining_daily_target:,.0f}**，需加强销售力度。")
    
    insights.append("")
    insights.append("### 二、短期销售表现")
    
    latest_data = get_data_by_date(df, latest_date)
    latest_sales = latest_data['销量'].sum()
    
    recent3_data = get_recent_days_data(df, 3)
    recent7_data = get_recent_days_data(df, 7)
    recent30_data = get_recent_days_data(df, 30)
    
    insights.append("")
    insights.append("📅 **昨日表现**")
    insights.append("")
    insights.append(f"- 目标销量：**{daily_target:,.0f}**")
    insights.append(f"- 实际销量：**{latest_sales:,}**")
    insights.append(f"- 完成率：**{(latest_sales / daily_target * 100):.2f}%**")
    insights.append("")
    
    prev_data = get_data_by_date(df, prev_date)
    prev_sales = prev_data['销量'].sum()
    prev_day_rate = (prev_sales / daily_target * 100)
    if latest_sales < prev_sales:
        insights.append(f"昨日表现较前一日（{prev_day_rate:.2f}%）有所回落，但仍保持在较好水平，对整体累计完成率继续形成正向贡献。")
    else:
        insights.append(f"昨日表现较前一日（{prev_day_rate:.2f}%）有所提升，继续保持良好势头。")
    
    insights.append("")
    insights.append("📈 **近3天表现**")
    insights.append("")
    recent3_sales = recent3_data['销量'].sum()
    recent3_target = daily_target * 3
    insights.append(f"- 实际销量：**{recent3_sales:,}** / {recent3_target:,.0f}")
    insights.append(f"- 完成率：**{(recent3_sales / recent3_target * 100):.2f}%**")
    insights.append("")
    if recent3_sales / recent3_target * 100 > 85:
        insights.append("近3天完成率超过85%，短期销售质量明显改善。")
    else:
        insights.append("近3天完成率有待提升，需关注短期表现。")
    
    insights.append("")
    insights.append("📊 **近7天表现**")
    insights.append("")
    recent7_sales = recent7_data['销量'].sum()
    recent7_target = daily_target * 7
    insights.append(f"- 实际销量：**{recent7_sales:,}** / {recent7_target:,.0f}")
    insights.append(f"- 完成率：**{(recent7_sales / recent7_target * 100):.2f}%**")
    insights.append("")
    insights.append("近7天保持稳定，说明整体销售节奏较前期有所恢复。")
    
    insights.append("")
    insights.append("📦 **近30天表现**")
    insights.append("")
    recent30_sales = recent30_data['销量'].sum()
    recent30_target = daily_target * 30
    insights.append(f"- 实际销量：**{recent30_sales:,}** / {recent30_target:,.0f}")
    insights.append(f"- 完成率：**{(recent30_sales / recent30_target * 100):.2f}%**")
    insights.append("")
    if recent30_sales / recent30_target * 100 > 85:
        insights.append("长期完成率保持在85%以上，整体经营基础稳定，但仍需继续努力。")
    else:
        insights.append("长期完成率有待提升，需加强整体经营策略。")
    
    insights.append("")
    insights.append("### 三、进度分析")
    insights.append("")
    insights.append("| 指标 | 当前值 |")
    insights.append("|------|--------|")
    insights.append(f"| 当月时间进度 | {time_progress:.2f}% |")
    insights.append(f"| 当月完成率 | {month_completion:.2f}% |")
    insights.append(f"| 进度差 | {progress_diff:.2f}% |")
    insights.append(f"| 季度时间进度 | {get_quarter_progress(latest_date):.2f}% |")
    insights.append(f"| 全年时间进度 | {get_year_progress(latest_date):.2f}% |")
    insights.append("")
    insights.append("**核心判断**")
    insights.append("")
    if month_completion < time_progress:
        insights.append("- 月度完成率落后时间进度，追赶压力较大。")
        insights.append(f"- 当前累计完成率约达到时间进度的 {(month_completion / time_progress * 100):.0f}%，需加快追赶步伐。")
        insights.append("- 后续若要实现目标，需持续维持高于当前水平的销售表现。")
    else:
        insights.append("- 月度完成率领先时间进度，表现良好。")
        insights.append(f"- 当前累计完成率达到时间进度的 {(month_completion / time_progress * 100):.0f}%，继续保持。")
    
    insights.append("")
    insights.append("### 四、平台趋势分析")
    insights.append("")
    
    platform_data = df.groupby(['平台', '日期']).agg({'销量': 'sum'}).reset_index()
    platform_latest = platform_data[platform_data['日期'].dt.date == latest_date]
    platform_prev = platform_data[platform_data['日期'].dt.date == prev_date]
    
    platform_target = daily_target / len(platform_latest['平台'].unique())
    
    for platform in platform_latest['平台'].unique():
        latest_platform_sales = platform_latest[platform_latest['平台'] == platform]['销量'].values[0]
        prev_platform_sales = platform_prev[platform_prev['平台'] == platform]['销量'].values[0] if len(platform_prev[platform_prev['平台'] == platform]) > 0 else latest_platform_sales
        
        platform_rate = (latest_platform_sales / platform_target) * 100
        prev_platform_rate = (prev_platform_sales / platform_target) * 100
        
        insights.append(f"**{platform}平台**")
        insights.append("")
        insights.append(f"- 最新完成率：**{platform_rate:.2f}%**")
        
        if platform_rate < prev_platform_rate:
            decline = prev_platform_rate - platform_rate
            insights.append(f"- 较昨日（{prev_platform_rate:.2f}%）回落 **{decline:.2f}个百分点**")
            if decline > 10:
                insights.append(f"- 波动较大，是整体达成的不确定因素")
        else:
            improvement = platform_rate - prev_platform_rate
            insights.append(f"- 较昨日（{prev_platform_rate:.2f}%）提升 **{improvement:.2f}个百分点**")
            if platform_rate > 95:
                insights.append(f"- 持续接近满额完成，表现非常稳定")
        insights.append("")
    
    insights.append("")
    insights.append("### 五、风险提示")
    insights.append("")
    
    risks = []
    if progress_diff < -5:
        risks.append(f"⚠️ 月度进度差为 **{progress_diff:.2f}%**，落后较多")
    if remaining_daily_target > 10000:
        risks.append(f"⚠️ 剩余日均目标升至 **{remaining_daily_target:,.0f}**，压力较大")
    if estimated_completion < 80:
        risks.append(f"⚠️ 预计完成率仅 **{estimated_completion:.2f}%**，需加强")
    if days_remaining < 15:
        risks.append(f"⚠️ 剩余天数仅 **{days_remaining}天**，追赶时间紧迫")
    
    if risks:
        for risk in risks:
            insights.append(risk)
    else:
        insights.append("✅ 当前经营状况良好，暂无重大风险")
    
    insights.append("")
    insights.append("### 六、经营建议")
    insights.append("")
    insights.append("🎯 **短期重点**")
    insights.append("")
    insights.append("- 优先恢复表现较弱的平台，稳定完成率")
    insights.append("- 延续表现优秀平台的高完成率状态")
    insights.append("- 聚焦高转化SKU和重点活动提升销量")
    insights.append("")
    insights.append("📈 **管理重点**")
    insights.append("")
    insights.append(f"- 将每日销量稳定提升至 **{remaining_daily_target:,.0f}+**")
    insights.append("- 实时监控各平台转化与投放效果")
    insights.append("- 按日复盘进度差变化，动态调整资源配置")
    insights.append("")
    insights.append("📌 **总结**")
    insights.append("")
    insights.append(f"截至 {latest_date_str}，当月累计销量 **{month_sales:,.0f}**，完成率为 **{month_completion:.2f}%**，")
    insights.append(f"预计本月完成率 **{estimated_completion:.2f}%**。")
    
    if progress_diff < 0:
        insights.append(f"当前落后时间进度 **{abs(progress_diff):.2f}个百分点**，")
        insights.append("需重点提升销售表现，确保月度目标达成。")
    else:
        insights.append(f"当前领先时间进度 **{progress_diff:.2f}个百分点**，")
        insights.append("继续保持当前态势，确保顺利完成月度目标。")
    
    return '\n'.join(insights)

def main():
    st.title("📊 销量BI系统")
    
    df = load_data()
    if df is None:
        return
    
    latest_date = get_latest_data_date(df)
    latest_date_str = latest_date.strftime("%Y/%m/%d")
    today_str = datetime.now().strftime("%Y/%m/%d")
    
    month_data = get_month_data(df, latest_date)
    month_sales = month_data['销量'].sum()
    month_completion = (month_sales / MONTHLY_TARGET) * 100
    
    st.subheader(f"数据更新日期: {today_str}")
    st.info(f"📅 最新数据日期: {latest_date_str}")
    
    st.markdown("---")
    st.subheader("🔍 数据筛选")
    
    platforms = df['平台'].unique().tolist()
    platforms.insert(0, '全部')
    selected_platform = st.selectbox('选择平台', platforms, index=0)
    
    min_date = df['日期'].min().date()
    max_date = df['日期'].max().date()
    
    if 'date_range' not in st.session_state:
        st.session_state.date_range = [min_date, max_date]
    
    date_col, clear_col = st.columns([3, 1])
    with date_col:
        st.session_state.date_range = st.date_input('选择日期范围', value=st.session_state.date_range, min_value=min_date, max_value=max_date)
    with clear_col:
        st.write("")
        st.write("")
        if st.button('清除筛选'):
            st.session_state.date_range = [min_date, max_date]
    
    date_range = st.session_state.date_range
    
    filtered_df = df.copy()
    if selected_platform != '全部':
        filtered_df = filtered_df[filtered_df['平台'] == selected_platform]
    if len(date_range) == 2:
        filtered_df = filtered_df[(filtered_df['日期'].dt.date >= date_range[0]) & (filtered_df['日期'].dt.date <= date_range[1])]
    
    filtered_latest_date = filtered_df['日期'].max().date() if not filtered_df.empty else latest_date
    filtered_latest_date_str = filtered_latest_date.strftime("%Y/%m/%d")
    
    filtered_month_data = filtered_df[(filtered_df['日期'].dt.date >= filtered_latest_date.replace(day=1)) & 
                                      (filtered_df['日期'].dt.date <= filtered_latest_date)]
    filtered_month_sales = filtered_month_data['销量'].sum()
    filtered_month_completion = (filtered_month_sales / MONTHLY_TARGET) * 100
    
    st.markdown("---")
    st.subheader("🔥 最新销量数据")
    
    col1, col2, col3, col4 = st.columns(4)
    
    filtered_latest_data = filtered_df[filtered_df['日期'].dt.date == filtered_latest_date]
    filtered_latest_sales = filtered_latest_data['销量'].sum()
    
    filtered_prev_date = filtered_latest_date - timedelta(days=1)
    filtered_prev_data = filtered_df[filtered_df['日期'].dt.date == filtered_prev_date]
    filtered_prev_sales = filtered_prev_data['销量'].sum()
    
    days_in_month = (filtered_latest_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    daily_target = MONTHLY_TARGET / days_in_month.day
    daily_completion = (filtered_latest_sales / daily_target) * 100
    
    with col1:
        delta = f"{((filtered_latest_sales - filtered_prev_sales) / max(filtered_prev_sales, 1) * 100):.2f}%"
        st.metric(f"{filtered_latest_date_str} 销量", 
                  value=f"{filtered_latest_sales:,}",
                  delta=delta,
                  delta_color="normal")
    
    with col2:
        st.metric(f"{filtered_latest_date_str} 完成率", 
                  value=f"{daily_completion:.2f}%",
                  delta_color="normal")
        st.caption(f"日目标: {daily_target:,.0f}")
    
    with col3:
        st.metric("当月累计销量", 
                  value=f"{filtered_month_sales:,}",
                  delta_color="normal")
    
    with col4:
        st.metric("当月完成率", 
                  value=f"{filtered_month_completion:.2f}%",
                  delta_color="normal")
        st.caption(f"目标销量: {MONTHLY_TARGET:,}")
    
    st.markdown("---")
    st.subheader("🤖 智能数据分析报告")
    
    analysis = auto_analysis(filtered_df)
    st.markdown(analysis)
    
    st.markdown("---")
    st.subheader("📈 销量指标概览")
    
    col5, col6, col7 = st.columns(3)
    
    filtered_recent3_data = filtered_df[(filtered_df['日期'].dt.date >= filtered_latest_date - timedelta(days=2)) & 
                                        (filtered_df['日期'].dt.date <= filtered_latest_date)]
    filtered_recent7_data = filtered_df[(filtered_df['日期'].dt.date >= filtered_latest_date - timedelta(days=6)) & 
                                        (filtered_df['日期'].dt.date <= filtered_latest_date)]
    filtered_recent30_data = filtered_df[(filtered_df['日期'].dt.date >= filtered_latest_date - timedelta(days=29)) & 
                                         (filtered_df['日期'].dt.date <= filtered_latest_date)]
    
    daily_target = MONTHLY_TARGET / ((filtered_latest_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)).day
    
    with col5:
        st.markdown("**近3天销量**")
        st.metric("总销量", f"{filtered_recent3_data['销量'].sum():,}")
        st.metric("日均销量", f"{(filtered_recent3_data['销量'].sum() / 3):,.0f}")
    
    with col6:
        st.markdown("**近7天销量**")
        st.metric("总销量", f"{filtered_recent7_data['销量'].sum():,}")
        st.metric("日均销量", f"{(filtered_recent7_data['销量'].sum() / 7):,.0f}")
    
    with col7:
        st.markdown("**近30天销量**")
        st.metric("总销量", f"{filtered_recent30_data['销量'].sum():,}")
        st.metric("日均销量", f"{(filtered_recent30_data['销量'].sum() / 30):,.0f}")
    
    st.markdown("---")
    st.subheader("✅ 完成率分析")
    
    col8, col9, col10 = st.columns(3)
    
    daily_actual = filtered_latest_sales
    week_actual = filtered_recent7_data['销量'].sum()
    month_actual = filtered_month_sales
    
    with col8:
        st.markdown("**日完成率**")
        daily_rate = (daily_actual / daily_target) * 100
        st.metric("完成率", f"{daily_rate:.2f}%")
        st.progress(min(daily_rate / 100, 1))
    
    with col9:
        st.markdown("**周完成率**")
        week_rate = (week_actual / (daily_target * 7)) * 100
        st.metric("完成率", f"{week_rate:.2f}%")
        st.progress(min(week_rate / 100, 1))
    
    with col10:
        st.markdown("**月完成率**")
        month_rate = (month_actual / MONTHLY_TARGET) * 100
        st.metric("完成率", f"{month_rate:.2f}%")
        st.progress(min(month_rate / 100, 1))
    
    st.markdown("---")
    st.subheader("⏰ 时间进度（基于最新数据日期）")
    
    col11, col12, col13 = st.columns(3)
    
    with col11:
        st.markdown("**当月时间进度**")
        month_p = get_month_progress(latest_date)
        st.metric("进度", f"{month_p:.2f}%")
        st.progress(month_p / 100)
    
    with col12:
        st.markdown("**当季时间进度**")
        quarter_p = get_quarter_progress(latest_date)
        st.metric("进度", f"{quarter_p:.2f}%")
        st.progress(quarter_p / 100)
    
    with col13:
        st.markdown("**全年时间进度**")
        year_p = get_year_progress(latest_date)
        st.metric("进度", f"{year_p:.2f}%")
        st.progress(year_p / 100)
    
    st.markdown("---")
    st.subheader("📉 销量趋势分析")
    
    daily_data = filtered_df.groupby(filtered_df['日期'].dt.date).agg({
        '销量': 'sum'
    }).reset_index()
    daily_data['日期'] = pd.to_datetime(daily_data['日期'])
    daily_data['中文日期'] = daily_data['日期'].dt.strftime('%Y年%m月%d日')
    daily_data['7日平均'] = daily_data['销量'].rolling(7).mean()
    
    fig = px.line(daily_data, x='中文日期', y=['销量', '7日平均'], 
                  title='每日销量趋势（含7日平均）',
                  template='plotly_white',
                  labels={'中文日期': '日期', 'value': '销量', 'variable': '指标'})
    fig.update_traces(mode='lines+markers', textposition='top center')
    st.plotly_chart(fig, use_container_width=True)
    
    monthly_data = filtered_df.groupby(filtered_df['日期'].dt.to_period('M')).agg({
        '销量': 'sum'
    }).reset_index()
    monthly_data['日期'] = monthly_data['日期'].astype(str)
    monthly_data['中文日期'] = monthly_data['日期'].apply(lambda x: f"{x[:4]}年{x[5:]}月")
    
    fig2 = px.bar(monthly_data, x='中文日期', y='销量', 
                  title='月度销量对比',
                  template='plotly_white',
                  labels={'中文日期': '月份', '销量': '销量'},
                  text=monthly_data['销量'].apply(lambda x: f"{x:,.0f}"))
    fig2.update_layout(uniformtext_minsize=8, uniformtext_mode='hide')
    st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("---")
    st.subheader("🏪 平台销量对比")
    
    platform_data = filtered_df.groupby('平台').agg({
        '销量': 'sum'
    }).reset_index()
    
    fig3 = px.pie(platform_data, values='销量', names='平台', 
                  title='平台销量占比',
                  template='plotly_white')
    st.plotly_chart(fig3, use_container_width=True)

if __name__ == "__main__":
    main()
