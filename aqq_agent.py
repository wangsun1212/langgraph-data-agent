import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from typing import TypedDict
import matplotlib.pyplot as plt
import ast
import re

load_dotenv()

st.set_page_config(
    page_title="AQQ Agent 数据分析智能助手",
    page_icon="🤖",
    layout="wide",
)

# ---------- 美化样式（只改样式，不包裹控件） ----------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #eef2fb 100%);
    }
    .main-title {
        font-size: 2rem;
        font-weight: 800;
        color: #1f2d50;
        letter-spacing: 1px;
    }
    .sub-title {
        color: #6b7a99;
        font-size: 0.95rem;
        margin-top: -6px;
    }
    .block-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #1f2d50;
        margin: 14px 0 10px 0;
    }
    /* 原生卡片容器美化 */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff;
        border-radius: 16px;
        border: 1px solid #e6ecf7 !important;
        box-shadow: 0 6px 24px rgba(68, 138, 255, 0.10);
        padding: 8px 10px;
    }
    /* 主按钮 */
    .stButton > button {
        background: linear-gradient(135deg, #448aff 0%, #6a5cff 100%);
        color: #ffffff;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1.6rem;
        font-weight: 600;
        box-shadow: 0 4px 14px rgba(68, 138, 255, 0.30);
    }
    .stDownloadButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">🤖 AQQ Agent 数据分析智能助手</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">上传私有数据表做计算分析，或直接提问获取公开统计数据与可视化图表</div>', unsafe_allow_html=True)
st.divider()


# ---------- Agent 状态 ----------
class AgentState(TypedDict):
    df: pd.DataFrame
    question: str
    pandas_code: str
    run_result: pd.DataFrame
    summary: str


llm = ChatOpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
    model=os.getenv("LLM_MODEL_NAME"),
    temperature=0,
)


def gen_code(state: AgentState):
    cols = ",".join(state["df"].columns.tolist())
    prompt = f"""
数据表字段：{cols}
用户分析需求：{state["question"]}
只输出可以直接运行的 pandas 代码，最终结果赋值给变量 res，不要额外解释文字。
"""
    resp = llm.invoke(prompt)
    return {"pandas_code": resp.content.strip()}


def exec_code(state: AgentState):
    local_vars = {"df": state["df"], "res": None, "pd": pd}
    try:
        exec(state["pandas_code"], {}, local_vars)
        return {"run_result": local_vars["res"]}
    except Exception as e:
        return {"run_result": pd.DataFrame([{"错误信息": str(e)}])}


def gen_summary(state: AgentState):
    prompt = f"""
用户问题：{state["question"]}
计算结果：{state["run_result"].to_string()}
用简洁通顺的中文给出分析结论。
"""
    resp = llm.invoke(prompt)
    return {"summary": resp.content.strip()}


builder = StateGraph(AgentState)
builder.add_node("gen_code", gen_code)
builder.add_node("exec_code", exec_code)
builder.add_node("gen_summary", gen_summary)
builder.set_entry_point("gen_code")
builder.add_edge("gen_code", "exec_code")
builder.add_edge("exec_code", "gen_summary")
builder.add_edge("gen_summary", END)
graph = builder.compile()


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


# ===================== 前端界面 =====================
mode = st.radio(
    "选择使用模式",
    ["📄 上传表格分析", "💬 直接提问（表格 + 柱状图 / 饼图）"],
    horizontal=True,
)

# ---------- 模式一：上传表格分析 ----------
if mode == "📄 上传表格分析":
    with st.container(border=True):
        uploaded_file = st.file_uploader("上传数据文件", type=["xlsx", "csv"])
        df = None

        if uploaded_file is not None:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            st.text("📋 原始数据预览")
            st.dataframe(df.head(10), use_container_width=True)

        question = st.text_input("请输入你的数据分析需求")
        submit_btn = st.button("🚀 开始查询", type="primary")

    if submit_btn:
        if df is None:
            st.warning("请先上传数据文件！")
        elif not question.strip():
            st.warning("请输入分析需求！")
        else:
            with st.spinner("AI 正在分析数据，请稍等..."):
                out = graph.invoke({
                    "df": df,
                    "question": question,
                    "pandas_code": "",
                    "run_result": pd.DataFrame(),
                    "summary": "",
                })
            with st.container(border=True):
                st.text("💻 自动生成分析代码")
                st.code(out["pandas_code"], language="python")

                st.text("📊 计算结果")
                result_df = out["run_result"]
                st.dataframe(result_df, use_container_width=True)

                if isinstance(result_df, pd.DataFrame) and not result_df.empty:
                    st.download_button(
                        "⬇️ 下载结果表格（CSV）",
                        data=to_csv_bytes(result_df),
                        file_name="分析结果.csv",
                        mime="text/csv",
                    )

                st.text("📌 AI 分析结论")
                st.write(out["summary"])

# ---------- 模式二：直接提问 ----------
else:
    with st.container(border=True):
        question = st.text_input("直接输入你的问题（要饼图/柱状图直接写在问题里）")
        submit_btn = st.button("🚀 提交问题", type="primary")

    if submit_btn:
        if not question.strip():
            st.warning("请输入问题！")
        else:
            with st.spinner("AI 正在整理数据并生成图表..."):
                prompt = f"""
用户需求：{question}
硬性输出规则，必须严格遵守，不要增加多余格式：
1. 先输出标准 markdown 表格；
2. 固定一行：【绘图数据】labels = [标签列表], values = [数值列表]，严格 python 列表格式；
3. 固定一行：【图表类型】饼图 或者 柱状图，以用户要求为准，用户没说默认柱状图；
4. 最后输出【分析结论】+ 文字说明；
不允许省略绘图数据！数据不足无法绘图才说明。
"""
                resp = llm.invoke(prompt)
                content = resp.content.strip()

            with st.container(border=True):
                st.text("📌 AI 回答结果")
                st.markdown(content)

                try:
                    label_match = re.search(r"labels\s*=\s*(\[.*?\])", content)
                    value_match = re.search(r"values\s*=\s*(\[.*?\])", content)
                    chart_match = re.search(r"【图表类型】\s*(饼图|柱状图)", content)

                    if label_match and value_match and chart_match:
                        labels = ast.literal_eval(label_match.group(1))
                        values = ast.literal_eval(value_match.group(1))
                        chart_type = chart_match.group(1)

                        if len(labels) == len(values) and len(labels) > 0:
                            chart_df = pd.DataFrame({"标签": labels, "数值": values})
                            st.download_button(
                                "⬇️ 下载数据表格（CSV）",
                                data=to_csv_bytes(chart_df),
                                file_name="提问结果.csv",
                                mime="text/csv",
                            )

                            n = len(labels)
                            fig, ax = plt.subplots(figsize=(max(7, n * 0.35), 5))
                            if chart_type == "饼图":
                                ax.pie(values, labels=labels, autopct="%.1f%%", startangle=90)
                                ax.axis("equal")
                                st.text("🥧 饼图可视化")
                            else:
                                bars = ax.bar(labels, values, color="#448aff")
                                ax.bar_label(bars)
                                ax.set_ylabel("数值")
                                plt.xticks(rotation=45, ha="right")
                                st.text("📊 柱状图可视化")
                            st.pyplot(fig)
                except Exception:
                    st.info("图表解析失败，表格和文字已正常展示")