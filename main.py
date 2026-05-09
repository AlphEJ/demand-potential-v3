"""需求势能3.0 - 主入口"""
import streamlit as st

# 定义所有页面（文件名不变，title改中文）
home = st.Page("home.py", title="首页", icon="🏠")
understanding = st.Page("pages/02_understanding.py", title="智能理解", icon="💬")
calculation = st.Page("pages/03_calculation.py", title="势能计算", icon="📊")
architecture = st.Page("pages/04_architecture.py", title="系统架构", icon="🔧")
config = st.Page("pages/05_config.py", title="模型配置", icon="⚙️")
ai_advice = st.Page("pages/06_ai_advice.py", title="智能建议", icon="💡")
agent = st.Page("pages/07_agent.py", title="智能体", icon="🤖")

# 创建导航
pg = st.navigation([home, understanding, calculation, architecture, config, ai_advice, agent])
pg.run()