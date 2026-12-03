"""校园记账本：用于 Python 实验展示的 Streamlit 小项目。"""

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent
COLUMNS = ["日期", "类型", "分类", "金额", "备注"]
EXPENSE_CATEGORIES = ["餐饮", "购物", "交通", "学习", "娱乐", "其他"]
INCOME_CATEGORIES = ["生活费", "兼职", "奖学金", "其他"]
COLORS = ["#28765C", "#79A889", "#B9CFA1", "#E8BE77", "#D5896F", "#9DA9BE"]


def validate_data(data: pd.DataFrame) -> pd.DataFrame:
    """检查导入的数据，统一日期和金额格式。金额均为正数。"""
    if not set(COLUMNS).issubset(data.columns):
        raise ValueError("CSV 必须包含：日期、类型、分类、金额、备注。")
    result = data[COLUMNS].copy()
    if result.empty:
        raise ValueError("CSV 中没有账单记录。")
    result["日期"] = pd.to_datetime(result["日期"], errors="coerce").dt.normalize()
    if result["日期"].isna().any():
        raise ValueError("日期格式错误，请使用 YYYY-MM-DD，例如 2026-12-01。")
    if not result["类型"].isin(["收入", "支出"]).all():
        raise ValueError("类型只能填写“收入”或“支出”。")
    result["金额"] = pd.to_numeric(result["金额"], errors="coerce")
    if (result["金额"].isna() | (result["金额"] <= 0) | ~result["金额"].lt(float("inf"))).any():
        raise ValueError("金额必须是大于 0 的有限数字。")
    if ((result["金额"] * 100 - (result["金额"] * 100).round()).abs() > 0.00001).any():
        raise ValueError("金额最多保留两位小数。")
    result["金额"] = result["金额"].round(2)
    if result["分类"].isna().any() or result["分类"].astype(str).str.strip().eq("").any():
        raise ValueError("每条记录都需要填写分类。")
    result["分类"] = result["分类"].astype(str).str.strip()
    result["备注"] = result["备注"].fillna("").astype(str)
    return result.sort_values("日期", ignore_index=True)


def load_demo() -> pd.DataFrame:
    return validate_data(pd.read_csv(ROOT / "data" / "demo.csv"))


def chart_style(fig):
    fig.update_layout(
        font=dict(family="Microsoft YaHei, sans-serif", color="#41584E", size=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=18, b=10), height=300,
        legend_title_text="", hoverlabel=dict(bgcolor="white"),
    )
    return fig


def main():
    st.set_page_config(page_title="校园记账本 | Python 实验", page_icon="🌿", layout="wide")
    st.markdown("""
    <style>
    .stApp { background: #F6F7F2; }
    .block-container { padding-top: 2.4rem; padding-bottom: 2rem; max-width: 1400px; }
    [data-testid="stSidebar"] { background: #EAF0E7; border-right: 1px solid #DDE5D8; }
    h1,h2,h3 { color: #203E30; letter-spacing: -.03em; }
    [data-testid="stMetric"] { background: white; padding: 19px 22px;
        border: 1px solid #E3E8DF; border-radius: 14px; }
    [data-testid="stMetricValue"] { color: #28765C; }
    div[data-testid="stVerticalBlockBorderWrapper"] > div { border-radius: 14px; }
    .eyebrow { color: #50816A; font-size: 12px; letter-spacing: 2px; font-weight: 600; }
    .intro { color: #78877C; font-size: 15px; margin: -4px 0 26px; }
    .side-title { font-size: 24px; font-weight: 700; color: #244E39; margin-bottom: 2px; }
    .footer { color: #849083; font-size: 12px; border-top: 1px solid #DFE6DB;
        padding-top: 18px; margin-top: 26px; }
    </style>
    """, unsafe_allow_html=True)

    if "bills" not in st.session_state:
        st.session_state.bills = load_demo()
    if "notice" in st.session_state:
        st.toast(st.session_state.pop("notice"), icon="✅")
    bills = st.session_state.bills

    with st.sidebar:
        st.markdown('<div class="side-title">🌿 校园记账本</div>', unsafe_allow_html=True)
        st.caption("CAMPUS WALLET · Python 实验")
        st.divider()
        st.markdown("#### 筛选账单")
        dates = st.date_input("日期范围", value=(bills["日期"].min().date(), bills["日期"].max().date()),
                              format="YYYY-MM-DD", key="date_range")
        kinds = st.multiselect("收支类型", ["收入", "支出"], default=["收入", "支出"])
        categories = st.multiselect("账单分类", sorted(bills["分类"].unique()), placeholder="全部分类")
        budget = st.number_input("本月支出预算（元）", min_value=1.0, value=2000.0, step=100.0)
        st.caption("预算按结束日期所在的整月计算，不受其他筛选影响。")
        st.divider()
        with st.expander("导入 CSV"):
            st.caption("上传同格式 CSV 替换当前账本；不会合并或修改原文件。")
            upload = st.file_uploader("选择账单文件", type=["csv"])
            if st.button("导入账本", width="stretch"):
                if upload is None:
                    st.warning("请先选择 CSV 文件。")
                else:
                    try:
                        imported = validate_data(pd.read_csv(upload))
                        st.session_state.bills = imported
                        st.session_state.pop("date_range", None)
                        st.session_state.notice = "账本导入成功"
                        st.rerun()
                    except (ValueError, UnicodeError, pd.errors.ParserError) as exc:
                        st.error(f"导入失败：{exc}")
            st.download_button("下载 CSV 模板", load_demo().to_csv(index=False).encode("utf-8-sig"),
                               file_name="账单模板.csv", mime="text/csv", width="stretch")
        if st.button("恢复示例数据", width="stretch"):
            st.session_state.bills = load_demo()
            st.session_state.pop("date_range", None)
            st.session_state.notice = "已恢复示例数据"
            st.rerun()
        st.caption("数据仅保存在当前会话中，刷新或关闭可能丢失。请及时导出 CSV。")

    st.markdown('<div class="eyebrow">MY CAMPUS / FINANCE OVERVIEW</div>', unsafe_allow_html=True)
    st.title("把生活记下来，让花费看得见。")
    st.markdown('<div class="intro">从一笔早餐到一份兼职收入，用 Python 整理你的校园小账本。</div>',
                unsafe_allow_html=True)
    if len(dates) != 2:
        st.info("请选择完整的开始日期和结束日期。")
        return
    start, end = map(pd.Timestamp, dates)
    mask = bills["日期"].between(start, end) & bills["类型"].isin(kinds)
    if categories:
        mask &= bills["分类"].isin(categories)
    filtered = bills.loc[mask].copy()
    expenses = filtered.loc[filtered["类型"].eq("支出")]
    income = filtered.loc[filtered["类型"].eq("收入"), "金额"].sum()
    expense = expenses["金额"].sum()
    st.caption(f"{start:%Y.%m.%d} — {end:%Y.%m.%d}　 /　共 {len(filtered)} 笔记录　 /　金额单位：人民币")
    for col, label, value in zip(st.columns(4), ["总收入", "总支出", "期间结余", "日均支出"],
                                  [income, expense, income - expense, expense / ((end - start).days + 1)]):
        col.metric(label, f"¥ {value:,.2f}")
    st.write("")

    overview, records, add = st.tabs(["📊 收支概览", "📋 账单明细", "✍️ 记一笔"])
    with overview:
        left, right = st.columns([1.35, 1])
        with left, st.container(border=True):
            st.markdown("#### 每日支出趋势")
            st.caption("看看你的钱，主要花在哪几天。")
            if expenses.empty:
                st.info("当前筛选范围内暂无支出记录。")
            else:
                daily = expenses.groupby("日期")["金额"].sum().reindex(pd.date_range(start, end), fill_value=0)
                fig = px.area(x=daily.index, y=daily.values, labels={"x": "日期", "y": "支出（元）"},
                              color_discrete_sequence=[COLORS[0]])
                fig.update_traces(line=dict(width=3), fillcolor="rgba(40,118,92,.12)")
                fig.update_xaxes(showgrid=False, tickformat="%m.%d")
                fig.update_yaxes(gridcolor="#E7ECE4", rangemode="tozero")
                st.plotly_chart(chart_style(fig), width="stretch", config={"displayModeBar": False})
        with right, st.container(border=True):
            st.markdown("#### 支出都去哪了")
            st.caption("按分类汇总，一眼找到花费重点。")
            if expenses.empty:
                st.info("添加一笔支出后，这里会显示分类图表。")
            else:
                grouped = expenses.groupby("分类", as_index=False)["金额"].sum().sort_values("金额", ascending=False)
                fig = px.pie(grouped, names="分类", values="金额", hole=.68, color_discrete_sequence=COLORS)
                fig.update_traces(textposition="outside", textinfo="label+percent", sort=False)
                fig.update_layout(showlegend=False, annotations=[dict(text=f"¥{expense:,.2f}<br>总支出",
                                      x=.5, y=.5, font_size=17, showarrow=False)])
                fig = chart_style(fig)
                fig.update_layout(margin=dict(l=45, r=45, t=30, b=55))
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        with st.container(border=True):
            month_expense = bills.loc[bills["类型"].eq("支出") &
                                      bills["日期"].dt.to_period("M").eq(end.to_period("M")), "金额"].sum()
            st.markdown(f"#### {end:%Y 年 %m 月} · 预算进度")
            st.progress(min(float(month_expense / budget), 1.0))
            remaining = budget - month_expense
            if remaining >= 0:
                st.caption(f"已支出 ¥{month_expense:,.2f} / 预算 ¥{budget:,.2f}　 ·　 还可支出 ¥{remaining:,.2f}")
            else:
                st.warning(f"已支出 ¥{month_expense:,.2f}，超出预算 ¥{-remaining:,.2f}。")
    with records:
        st.markdown("#### 每一笔，都有迹可循")
        display = filtered.sort_values("日期", ascending=False).copy()
        display["日期"] = display["日期"].dt.strftime("%Y-%m-%d")
        st.dataframe(display, hide_index=True, width="stretch",
                     column_config={"金额": st.column_config.NumberColumn("金额（元）", format="%.2f")})
        st.download_button("↓ 导出筛选后的账单", display.to_csv(index=False).encode("utf-8-sig"),
                           file_name="校园账单.csv", mime="text/csv")
    with add:
        st.markdown("#### 今天，又发生了什么？")
        st.caption("金额填写正数，收支方向由“类型”决定。新增记录可能位于当前筛选范围之外。")
        kind = st.radio("类型", ["支出", "收入"], horizontal=True)
        with st.form("new_bill", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            record_date = c1.date_input("日期", value=date.today())
            category = c2.selectbox("分类", EXPENSE_CATEGORIES if kind == "支出" else INCOME_CATEGORIES)
            amount = c3.number_input("金额（元）", min_value=0.01, value=20.0, step=1.0, format="%.2f")
            note = st.text_input("备注", placeholder="例如：和室友一起吃午饭", max_chars=100)
            if st.form_submit_button("保存这笔账", type="primary"):
                row = pd.DataFrame([[pd.Timestamp(record_date), kind, category, amount, note]], columns=COLUMNS)
                st.session_state.bills = validate_data(pd.concat([bills, row], ignore_index=True))
                st.session_state.notice = "记录已保存，可在账单明细中查看"
                st.rerun()
    st.markdown('<div class="footer">🌿 校园记账本 · Python 实验项目　 |　 Streamlit + Pandas + Plotly　 |　 内置数据为虚构演示数据</div>',
                unsafe_allow_html=True)


if __name__ == "__main__":
    main()
