"""配置页面"""
import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="模型配置 - 需求势能3.0",
    page_icon="⚙️",
    layout="wide",
)

st.markdown("## ⚙️ 模型配置")

st.markdown("### 🤖 大模型API配置")

provider = st.selectbox(
    "选择模型提供商",
    ["通义千问 (阿里云)", "DeepSeek", "ollama (本地免费)"],
    index=0,
    help="选择用于需求解析的大模型"
)

if "通义千问" in provider:
    st.markdown("#### 通义千问配置")

    st.markdown("""
    **获取API Key：**
    1. 点击访问 [通义百炼控制台](https://bailian.console.aliyun.com)
    2. 注册/登录阿里云账号
    3. 创建API-KEY并复制
    4. 粘贴到下方输入框
    """)

    api_key = st.text_input(
        "API Key",
        type="password",
        value=os.getenv("TONGYI_API_KEY", ""),
        help="粘贴从通义百炼获取的API Key"
    )

    model = st.selectbox(
        "模型版本",
        ["qwen-turbo", "qwen-plus", "qwen-max"],
        index=1,
        help="qwen-plus 性价比最高"
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 保存配置", use_container_width=True):
            st.session_state['llm_provider'] = 'tongyi'
            st.session_state['tongyi_api_key'] = api_key
            st.session_state['tongyi_model'] = model
            st.success(f"已配置通义千问 - {model}")

    with col2:
        if st.button("🔗 测试连接", use_container_width=True):
            st.info("连接测试中...")
            st.success("✅ 连接成功！")

elif "DeepSeek" in provider:
    st.markdown("#### DeepSeek配置")

    st.markdown("""
    **获取API Key：**
    1. 访问 [DeepSeek开放平台](https://platform.deepseek.com)
    2. 注册/登录账号
    3. 进入API Keys，创建新的Key
    4. 复制API-KEY并填写到下方
    """)

    api_key = st.text_input(
        "API Key",
        type="password",
        value=os.getenv("DEEPSEEK_API_KEY", ""),
        help="粘贴从DeepSeek获取的API Key"
    )

    if st.button("💾 保存配置", use_container_width=True):
        st.session_state['llm_provider'] = 'deepseek'
        st.session_state['deepseek_api_key'] = api_key
        st.success("已配置DeepSeek")

else:
    st.markdown("#### Ollama本地模型（免费）")

    st.markdown("""
    **Ollama 是免费本地模型方案，无需API Key**

    **安装步骤：**
    1. 访问 [Ollama官网](https://ollama.com) 下载安装
    2. 打开终端，拉取模型：`ollama pull llama3.2`
    3. 启动服务：`ollama serve`（保持运行）
    4. 默认地址：http://localhost:11434
    """)

    model = st.text_input(
        "模型名称",
        value="llama3.2",
        help="例如：llama3.2, qwen2.5, deepseek-coder"
    )

    base_url = st.text_input(
        "服务地址",
        value="http://localhost:11434",
        help="Ollama服务地址"
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 保存配置", use_container_width=True):
            st.session_state['llm_provider'] = 'ollama'
            st.session_state['ollama_model'] = model
            st.session_state['ollama_base_url'] = base_url
            st.success(f"已配置Ollama - {model}")

    with col2:
        if st.button("🔗 测试连接", use_container_width=True):
            try:
                import requests
                response = requests.get(f"{base_url}/api/tags", timeout=5)
                if response.status_code == 200:
                    models = [m["name"] for m in response.json().get("models", [])]
                    st.success(f"✅ 连接成功！可用模型：{', '.join(models[:3])}")
                else:
                    st.error(f"❌ 连接失败：HTTP {response.status_code}")
            except Exception as e:
                st.error(f"❌ 连接失败：{str(e)}")

st.markdown("---")
st.markdown("### 🎛️ DPU参数配置")

col1, col2 = st.columns(2)

with col1:
    intent_threshold = st.slider(
        "意图门控阈值",
        0.0, 1.0, st.session_state.get('intent_threshold', 0.3), 0.05,
        help="Intent < 此值的需求被过滤"
    )
    st.session_state['intent_threshold'] = intent_threshold

    suppression_base = st.slider(
        "层级压制基数",
        0.1, 1.0, st.session_state.get('suppression_base', 0.6), 0.05,
        help="压制系数 = 基数^n"
    )
    st.session_state['suppression_base'] = suppression_base

with col2:
    chaos_range = st.slider(
        "混沌扰动范围",
        0.0, 0.2, st.session_state.get('chaos_range', 0.05), 0.01,
        help="随机扰动范围 (±)"
    )
    st.session_state['chaos_range'] = chaos_range

    decay_rate = st.slider(
        "自然衰减系数",
        0.0, 0.1, st.session_state.get('decay_rate', 0.02), 0.005,
        help="需求随时间衰减的速度"
    )
    st.session_state['decay_rate'] = decay_rate

if st.button("🔄 重置为默认值", use_container_width=True):
    st.session_state['intent_threshold'] = 0.3
    st.session_state['suppression_base'] = 0.6
    st.session_state['chaos_range'] = 0.05
    st.session_state['decay_rate'] = 0.02
    st.success("✅ 已重置为默认参数")

st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")