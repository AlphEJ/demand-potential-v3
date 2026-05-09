"""需求势能3.0 - 智能体执行页面"""
import streamlit as st
import sys
import os
import requests
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="智能体执行 - 需求势能3.0",
    page_icon="🤖",
    layout="wide",
)

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.json")


def load_config():
    """读取配置文件，如果不存在则返回默认配置"""
    default_config = {
        "openclaw": {
            "base_url": "http://localhost:18789",
            "token": "DpU3xK9mR7wQ2nB5vF8jL4hY6tC"
        }
    }
    try:
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
                if "openclaw" not in config:
                    config["openclaw"] = default_config["openclaw"]
                return config
    except Exception:
        pass
    return default_config


def save_config(config):
    """保存配置到文件"""
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def init_session_state():
    """初始化session_state"""
    config = load_config()
    oc_config = config.get("openclaw", {})

    if "agent_messages" not in st.session_state:
        st.session_state.agent_messages = []
    if "provider" not in st.session_state:
        st.session_state.provider = "通义千问 (阿里云)"
    if "openclaw_connected" not in st.session_state:
        st.session_state.openclaw_connected = False
    if "openclaw_base_url" not in st.session_state:
        st.session_state.openclaw_base_url = oc_config.get("base_url", "http://localhost:18789")
    if "openclaw_token" not in st.session_state:
        st.session_state.openclaw_token = oc_config.get("token", "DpU3xK9mR7wQ2nB5vF8jL4hY6tC")


init_session_state()


def get_llm_client(provider, api_key, model, base_url="http://localhost:11434"):
    """获取LLM客户端"""
    try:
        from llm_client.factory import LLMFactory

        if "通义千问" in provider:
            if not api_key:
                return None, "请先配置通义千问API Key"
            return LLMFactory.create_client('tongyi', api_key=api_key, model=model), None
        elif "DeepSeek" in provider:
            if not api_key:
                return None, "请先配置DeepSeek API Key"
            return LLMFactory.create_client('deepseek', api_key=api_key), None
        else:
            return LLMFactory.create_client('ollama', model=model, base_url=base_url), None
    except Exception as e:
        return None, f"初始化LLM客户端失败：{str(e)}"


def check_openclaw_connection(base_url, token):
    """检查OpenClaw连接状态（包含Token验证）"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(
            f"{base_url}/tools/invoke",
            headers=headers,
            json={"tool": "browser", "action": "ping", "args": {}, "sessionKey": "main"},
            timeout=5
        )
        
        if response.status_code == 200:
            return True
        elif response.status_code == 401:
            return False
        else:
            return True
    except:
        return False


def execute_with_openclaw_tool(base_url, action_type, args, token, timeout=120):
    """
    调用OpenClaw工具执行任务
    
    Args:
        base_url: OpenClaw服务地址
        action_type: 操作类型，如 "open"（打开URL）、"navigate"（导航）等
        args: 操作参数
        token: 认证Token
        timeout: 超时时间
    """
    url = f"{base_url}/tools/invoke"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "tool": "browser",
        "action": action_type,
        "args": args,
        "sessionKey": "main"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=timeout)
        if response.status_code == 200:
            return {"success": True, "result": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def execute_with_openclaw_chat(base_url, messages, model="ollama/gemma4", token="DpU3xK9mR7wQ2nB5vF8jL4hY6tC", timeout=120):
    """通过OpenClaw发送消息，尝试多种端点"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": messages
    }
    
    endpoints = [
        "/v1/chat/completions",
        "/api/chat/completions",
        "/chat/completions",
        "/api/v1/chat/completions"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.post(
                f"{base_url}{endpoint}",
                headers=headers,
                json=payload,
                timeout=timeout
            )
            if response.status_code == 200:
                result = response.json()
                content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                return {"success": True, "content": content}
            elif response.status_code == 401:
                return {"success": False, "error": "认证失败，请检查Token是否正确"}
        except:
            continue
    
    return {"success": False, "error": "未找到可用的聊天接口"}


def generate_response_with_llm(user_input, demand_analysis, llm_client, temperature=0.7):
    """调用LLM生成响应"""
    dpu_note = "【重要说明】DPU = Demand Processing Unit（需求处理单元），是一种基于马斯洛需求层次理论的 AI 价值判断引擎，不是硬件加速器。"

    prompt = f"""{dpu_note}

你是一个智能助手，能够理解用户的需求并提供帮助。用户表达了以下需求：

{user_input}

我已经通过DPU（需求势能引擎）分析了用户的需求优先级：

需求优先级排序：
{demand_analysis}

请根据以上分析结果，对用户的需求进行理解并给出回应。要求：
1. 首先总结用户的核心需求
2. 结合需求优先级分析，给出合理的建议或回应
3. 语气友好、有同理心
4. 如果有冲突需求，给出平衡建议
"""

    try:
        response = llm_client.generate(prompt, temperature=temperature)
        return response.content
    except Exception as e:
        return f"生成响应时出错：{str(e)}"


# ========== 侧边栏配置 ==========
with st.sidebar:
    st.markdown("### ⚙️ LLM配置")

    provider = st.selectbox(
        "选择模型",
        ["通义千问 (阿里云)", "DeepSeek", "Ollama (本地免费)"],
        index=0,
        help="选择用于生成响应的大模型"
    )

    api_key = ""
    base_url = "http://localhost:11434"
    model = "llama3.2"
    temperature = 0.7

    if "通义千问" in provider:
        api_key = st.text_input(
            "API Key",
            type="password",
            value=st.session_state.get('tongyi_api_key', ""),
            placeholder="sk-xxxxxxxxxxxxxxxx",
            help="从阿里云通义百炼获取"
        )
        model = st.selectbox(
            "模型版本",
            ["qwen-turbo", "qwen-plus", "qwen-max"],
            index=1,
            help="qwen-plus 性价比最高"
        )
        temperature = st.slider("温度参数", 0.0, 1.0, 0.7, 0.05)

        if st.button("💾 保存配置", use_container_width=True):
            st.session_state['llm_provider'] = 'tongyi'
            st.session_state['tongyi_api_key'] = api_key
            st.session_state['tongyi_model'] = model
            st.success("✅ 配置已保存")

    elif "DeepSeek" in provider:
        api_key = st.text_input(
            "API Key",
            type="password",
            value=st.session_state.get('deepseek_api_key', ""),
            placeholder="sk-xxxxxxxxxxxxxxxx",
            help="从DeepSeek开放平台获取"
        )
        model = st.selectbox(
            "模型版本",
            ["deepseek-chat", "deepseek-r1"],
            index=0,
            help="deepseek-chat 适合对话，deepseek-r1 能力更强"
        )
        temperature = st.slider("温度参数", 0.0, 1.0, 0.7, 0.05)

        if st.button("💾 保存配置", use_container_width=True):
            st.session_state['llm_provider'] = 'deepseek'
            st.session_state['deepseek_api_key'] = api_key
            st.session_state['deepseek_model'] = model
            st.success("✅ 配置已保存")

    else:
        model = st.text_input("模型名称", value=st.session_state.get('ollama_model', 'llama3.2'))
        base_url = st.text_input("服务地址", value=st.session_state.get('ollama_base_url', 'http://localhost:11434'))
        temperature = st.slider("温度参数", 0.0, 1.0, 0.7, 0.05)

        if st.button("💾 保存配置", use_container_width=True):
            st.session_state['llm_provider'] = 'ollama'
            st.session_state['ollama_model'] = model
            st.session_state['ollama_base_url'] = base_url
            st.success("✅ 配置已保存")

    st.markdown("---")

    st.markdown("### 🔧 OpenClaw 执行层（可选）")

    openclaw_base_url = st.text_input(
        "连接地址",
        value=st.session_state.get('openclaw_base_url', 'http://localhost:18791'),
        help="OpenClaw服务地址"
    )
    st.session_state.openclaw_base_url = openclaw_base_url

    openclaw_token = st.text_input(
        "访问密码",
        type="password",
        value=st.session_state.get('openclaw_token', 'DpU3xk9mR7wQ2nB5vF8jL4nY6tC'),
        help="OpenClaw认证Token"
    )
    st.session_state.openclaw_token = openclaw_token

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔍 检测连接", use_container_width=True):
            with st.spinner("检测中..."):
                connected = check_openclaw_connection(openclaw_base_url, openclaw_token)
                st.session_state.openclaw_connected = connected
            st.rerun()

    with col2:
        if st.button("💾 保存密码", use_container_width=True):
            config = load_config()
            config["openclaw"]["base_url"] = openclaw_base_url
            config["openclaw"]["token"] = openclaw_token
            if save_config(config):
                st.success("✅ 配置已保存（重启不丢失）")
            else:
                st.error("❌ 保存失败")

    if st.session_state.openclaw_connected:
        st.success("🟢 已连接")
    else:
        st.warning("⚠️ 未连接")

    st.markdown("""
    <div style="background-color: #e3f2fd; border: 1px solid #2196f3; border-radius: 8px; padding: 15px; margin: 10px 0;">
        <p style="margin: 0; color: #1565c0; font-size: 14px;">
            <strong>🚀 首次使用？先启动 OpenClaw！</strong><br><br>
            在终端执行以下命令启动 OpenClaw：<br>
            <code style="background-color: #f8f9fa; padding: 2px 6px; border-radius: 4px; color: #d32f2f;">openclaw gateway --port 18791 --token DpU3xk9mR7wQ2nB5vF8jL4nY6tC</code>
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div style="background-color: #e3f2fd; padding: 15px; border-radius: 8px;">
        <p style="margin: 0; color: #1565c0;"><strong>📖 使用说明</strong></p>
        <ul style="margin: 8px 0 0 0; padding-left: 20px; color: #424242; font-size: 13px;">
            <li>获取 API Key：<a href="https://bailian.console.aliyun.com" target="_blank">通义百炼</a></li>
            <li>或使用免费的 <a href="https://ollama.com" target="_blank">Ollama</a> 本地模型</li>
            <li>配置后即可与智能助手对话</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑️ 清空对话", use_container_width=True):
        st.session_state.agent_messages = []
        st.rerun()


# ========== 主区域：聊天界面 ==========

# 显示当前模式状态栏
if st.session_state.openclaw_connected:
    st.success("🤖 聊天 + 执行模式 | OpenClaw 已连接")
else:
    st.info("💬 纯聊天模式 | OpenClaw 未连接")

st.markdown("## 🤖 智能体执行")
st.markdown("### 大模型理解 + DPU 需求分析")

# 显示历史消息
for msg in st.session_state.agent_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 聊天输入框
if prompt := st.chat_input("输入你的需求，例如：我饿了想吃东西，但明天有个重要的面试要准备..."):
    # 添加用户消息
    st.session_state.agent_messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Step 1: DPU分析需求优先级
    with st.chat_message("assistant"):
        with st.spinner("🧠 DPU正在分析需求优先级..."):
            try:
                from core.engine import DemandPotentialEngine
                from core.config import DPUConfig

                engine = DemandPotentialEngine(DPUConfig())
                dpu_result = engine.process(prompt)

                # 显示DPU分析结果
                st.markdown("**📋 DPU需求分析：**")
                if dpu_result.demand_ranking:
                    demand_text = ""
                    for r in dpu_result.demand_ranking[:3]:
                        st.markdown(f"- {r['need']}（势能：{r['potential']:.2f}）")
                        demand_text += f"{r['rank']}. {r['need']} (势能: {r['potential']:.4f}, 层级: {r['layer']})\n"
                else:
                    st.markdown("- 未识别到明确需求")
                    demand_text = "未识别到明确需求"

            except Exception as e:
                st.markdown(f"⚠️ DPU分析跳过：{str(e)}")
                demand_text = "DPU分析不可用"

        st.markdown("---")

        # Step 2 & 3: 根据OpenClaw连接状态决定调用方式
        if st.session_state.openclaw_connected:
            # OpenClaw已连接：先尝试使用OpenClaw的browser工具
            # 简单地从用户输入中提取URL或目标
            url_to_open = prompt
            
            # 如果用户提到B站，自动使用bilibili.com
            if "B站" in prompt or "bilibili" in prompt.lower():
                url_to_open = "https://www.bilibili.com"
            
            with st.spinner("🤖 OpenClaw 正在执行任务..."):
                result = execute_with_openclaw_tool(
                    base_url=st.session_state.openclaw_base_url,
                    action_type="open",
                    args={"url": url_to_open},
                    token=st.session_state.openclaw_token
                )

                if result["success"]:
                    response = f"✅ 已通过OpenClaw执行任务！\n\n结果：{str(result.get('result', ''))}"
                    st.markdown(response)
                    st.session_state.agent_messages.append({
                        "role": "assistant",
                        "content": response
                    })
                else:
                    st.warning(f"⚠️ OpenClaw执行失败（{result['error']}），回退到普通LLM...")
                    llm_client, error = get_llm_client(provider, api_key, model, base_url)
                    
                    if error:
                        st.error(f"❌ LLM客户端初始化失败：{error}")
                        st.markdown("请先在左侧配置LLM模型")
                        st.session_state.agent_messages.append({
                            "role": "assistant",
                            "content": f"❌ LLM客户端初始化失败：{error}\n\n请先在左侧配置LLM模型"
                        })
                    else:
                        response_text = generate_response_with_llm(prompt, demand_text, llm_client, temperature)
                        st.markdown(response_text)
                        st.session_state.agent_messages.append({
                            "role": "assistant",
                            "content": response_text
                        })
        else:
            # OpenClaw未连接：调用普通LLM生成回复
            llm_client, error = get_llm_client(provider, api_key, model, base_url)

            if error:
                st.error(f"❌ LLM客户端初始化失败：{error}")
                st.markdown("请先在左侧配置LLM模型")
                st.session_state.agent_messages.append({
                    "role": "assistant",
                    "content": f"❌ LLM客户端初始化失败：{error}\n\n请先在左侧配置LLM模型"
                })
            else:
                with st.spinner("🤖 大模型正在理解并生成回复..."):
                    response_text = generate_response_with_llm(prompt, demand_text, llm_client, temperature)
                    st.markdown(response_text)
                    st.session_state.agent_messages.append({
                        "role": "assistant",
                        "content": response_text
                    })


st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")