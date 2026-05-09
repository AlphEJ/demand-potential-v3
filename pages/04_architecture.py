"""系统架构页面"""
import streamlit as st
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="系统架构 - 需求势能3.0",
    page_icon="🔧",
    layout="wide",
)

st.markdown("## 🔧 系统架构")

st.markdown("### 🌳 道-体-果三层架构")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    **🌱 道（根）- DPU核心引擎**

    算法内核：
    - 12维需求体系
    - 4步势能计算
    - 层级压制机制
    - 12×12关联矩阵
    - 三层冲突仲裁
    """)

with col2:
    st.markdown("""
    **🌿 体（干）- 理解机制层**

    认知处理：
    - 语义编码
    - 长时记忆接入
    - 场景记忆提取
    - 关联网络构建
    - LLM意图解析
    """)

with col3:
    st.markdown("""
    **🍃 果（叶）- 行为输出层**

    应用接口：
    - Streamlit界面
    - FastAPI服务
    - 插件应用系统
    - 场景决策
    - 行为优化
    """)

st.markdown("---")
st.markdown("### 📊 五层需求空间（马斯洛原生版）")

data = {
    "层级": ["L0", "L1", "L2", "L3", "L4"],
    "名称": ["生理层", "安全层", "社交/情感层", "尊重/自尊层", "自我实现层"],
    "具体需求": [
        "D1 生理生存",
        "D2 安全稳定",
        "D3 社交归属 / D4 情感陪伴",
        "D5 尊重认可 / D6 认知求知",
        "D7 审美价值 / D8 自我实现 / D9-D12 衍生需求"
    ],
    "层级因子": ["1.0", "1.0", "0.85", "0.85", "0.70"],
    "核心动机": [
        "维持生命存在",
        "保障稳定安全",
        "建立情感联结",
        "获得尊重认同",
        "实现个人潜能"
    ]
}

df = pd.DataFrame(data)
st.table(df)

st.markdown("---")
st.markdown("### 🛠️ 技术栈")

tech_data = {
    "层级": ["核心算法", "LLM接入", "前端展示", "API服务"],
    "技术": ["Python + NumPy", "OpenAI兼容API", "Streamlit", "FastAPI"],
    "说明": [
        "纯数学计算，无训练",
        "通义千问/DeepSeek/Ollama",
        "交互式Web界面",
        "RESTful API接口"
    ]
}

df_tech = pd.DataFrame(tech_data)
st.table(df_tech)

st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")