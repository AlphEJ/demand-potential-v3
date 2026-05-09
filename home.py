"""需求势能3.0 - 首页"""
import streamlit as st

st.set_page_config(
    page_title="需求势能3.0 - DPU",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🧠 需求势能3.0</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI智能体价值判断与需求调度处理器 (DPU)</div>', unsafe_allow_html=True)

st.markdown("""
### 📌 项目简介

**需求势能3.0** 是一个基于**马斯洛需求层次理论**的AI价值判断引擎。

它解决了当前AI Agent的一个核心问题：**知道什么对人类更重要**。

当用户说"我饿了，但明天有个重要面试"时，DPU能够：
- 识别出"生理生存"和"安全稳定"两个需求
- 根据马斯洛层级，判断"先吃饭"优先级更高
- 给出合理的执行建议
""")

st.markdown("---")
st.markdown("### 🎯 核心特性")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    **📊 12维需求体系**

    基于马斯洛五层理论，细化为12个维度：
    - D1-D2: 生理/安全（基础层）
    - D3-D6: 社交/尊重（心理层）
    - D7-D12: 自我实现（成长层）
    """)

with col2:
    st.markdown("""
    **⚡ 4步势能计算**

    数学化需求优先级：
    1. 意图门控过滤
    2. 基础势能计算
    3. 关联耦合修正
    4. 衰减老化调整
    """)

with col3:
    st.markdown("""
    **🎛️ 三层仲裁机制**

    解决需求冲突：
    1. 层级仲裁（底层优先）
    2. 势能仲裁（高者优先）
    3. 等待仲裁（防饥饿）
    """)

st.markdown("---")
st.markdown("### 🚀 快速开始")

st.info("""
👉 点击左侧菜单：
- **💬 智能理解** - 输入你的困扰，AI分析需求优先级
- **📊 势能计算** - 查看详细的势能计算过程
- **🔧 系统架构** - 了解DPU的技术架构
- **⚙️ 模型配置** - 配置大模型API
""")

st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")