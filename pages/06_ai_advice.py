"""智能建议生成页面"""
import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="智能建议 - 需求势能3.0",
    page_icon="💡",
    layout="wide",
)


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


def generate_advice_with_llm(user_input, demand_analysis, llm_client, temperature=0.7, version='brief', top_demand=None, top_potential=None):
    """调用LLM生成具体建议"""
    
    dpu_note = "【重要说明】DPU = Demand Processing Unit（需求处理单元），是一种基于马斯洛需求层次理论的 AI 价值判断引擎，不是硬件加速器。"
    
    if version == 'brief':
        demand_info = f"用户的最高需求是「{top_demand}」，势能值为{top_potential:.4f}"
        
        prompt = f"""{dpu_note}

你是一个善解人意的生活顾问。用户表达了以下困惑：

{user_input}

我已经通过DPU（需求势能引擎）分析了用户的需求优先级：

需求优先级排序：
{demand_analysis}

{demand_info}

现在请用自然、口语化的方式给用户建议，就像朋友聊天一样。要求：
1. 开头直接说重点，比如"听我说，你现在最需要的是..."
2. 结合DPU的分析结果，但不要直接说"势能值"这样的技术词
3. 给出2-4个具体、可操作的建议，每条建议前面可以用🔴🟡🟢这样的表情来标注优先级
4. 语气要温暖、鼓励、有同理心
5. 简洁明了，不超过300字
6. 不要用"核心结论"、"关键动作"这样生硬的标题

就像朋友聊天一样自然地说出来。
"""
    else:
        prompt = f"""{dpu_note}

你是一个需求优先级分析助手。用户表达了以下困惑：

{user_input}

我已经通过DPU（需求势能引擎）分析了用户的需求优先级：

需求优先级排序：
{demand_analysis}

现在请生成详细的执行建议（适合用户日常使用）。要求：
1. 分步骤给出建议
2. 每一步都要有具体的行动指引
3. 考虑用户提到的冲突需求，给出平衡方案
4. 建议要实用、可执行
5. 语气要鼓励、积极

请用以下格式输出：

---
## 🎯 核心建议

[一句话概括最重要的事]

## 📝 分步执行计划

### 第1步：[标题]
[具体做法]
[为什么这样做]

### 第2步：[标题]
[具体做法]
[为什么这样做]

...（根据需要添加步骤）

## ⚖️ 需求平衡建议

[如何平衡用户的冲突需求]

## 💪 鼓励语

[一句鼓励的话]
---
"""

    try:
        response = llm_client.generate(prompt)
        return response.content
    except Exception as e:
        return f"生成建议时出错：{str(e)}"


# 初始化状态
if "advice_version" not in st.session_state:
    st.session_state["advice_version"] = "🎯 简短版"
if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None
if "ai_advice_detailed" not in st.session_state:
    st.session_state["ai_advice_detailed"] = None
if "ai_advice_brief" not in st.session_state:
    st.session_state["ai_advice_brief"] = None
if "user_question" not in st.session_state:
    st.session_state["user_question"] = ""
if "demand_text" not in st.session_state:
    st.session_state["demand_text"] = ""


with st.sidebar:
    st.markdown("## ⚙️ 模型配置")

    # 默认变量初始化
    api_key = ""
    base_url = "http://localhost:11434"
    model = "llama3.2"
    temperature = 0.7

    provider = st.selectbox(
        "选择模型",
        ["通义千问 (阿里云)", "DeepSeek", "Ollama (本地免费)"],
        index=0,
        help="选择用于生成建议的大模型"
    )

    if "通义千问" in provider:
        api_key = st.text_input(
            "API Key",
            type="password",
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
        model = st.text_input("模型名称", value="llama3.2")
        base_url = st.text_input("服务地址", value="http://localhost:11434")
        temperature = st.slider("温度参数", 0.0, 1.0, 0.7, 0.05)

        if st.button("💾 保存配置", use_container_width=True):
            st.session_state['llm_provider'] = 'ollama'
            st.session_state['ollama_model'] = model
            st.session_state['ollama_base_url'] = base_url
            st.success("✅ 配置已保存")

    st.markdown("---")

    st.markdown("""
    <div style="background-color: #e3f2fd; padding: 15px; border-radius: 8px;">
        <p style="margin: 0; color: #1565c0;"><strong>📖 使用说明</strong></p>
        <ul style="margin: 8px 0 0 0; padding-left: 20px; color: #424242; font-size: 13px;">
            <li>获取 API Key：<a href="https://bailian.console.aliyun.com" target="_blank">通义百炼</a></li>
            <li>或使用免费的 <a href="https://ollama.com" target="_blank">Ollama</a> 本地模型</li>
            <li>配置后即可生成智能建议</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


st.title("💡 智能建议生成")
st.caption("DPU分析 + AI生成 · 更强的理解能力")

st.markdown("### 📋 工作流程")
st.markdown("""
1. 👂 **输入问题** - 描述你的困惑或处境
2. 🔍 **DPU分析** - 自动识别需求优先级
3. 🤖 **AI生成** - 根据分析结果生成具体建议
""")

st.markdown("---")

st.markdown("### 🎯 选择建议版本")
selected_version = st.radio(
    "建议版本",
    ["🎯 简短版", "📋 详细版"],
    index=0 if st.session_state["advice_version"] == "🎯 简短版" else 1,
    horizontal=True,
    label_visibility="collapsed"
)
st.session_state["advice_version"] = selected_version

# 如果用户已经分析过问题，显示之前的输入；否则显示空输入框
default_value = st.session_state.get("user_question", "") if st.session_state.get("analysis_result") is not None else ""
user_question = st.text_area(
    "请输入你的问题或困惑...",
    value=default_value,
    placeholder="例如：我最近工作压力很大，经常加班到很晚，但我觉得这样下去身体会出问题，而且也没什么时间陪家人...",
    height=120
)

col1, col2 = st.columns([1, 4])
with col1:
    analyze_btn = st.button("🚀 开始分析", type="primary", use_container_width=True)
with col2:
    if st.button("🔄 重新加载引擎", use_container_width=True):
        for key in ["engine", "analysis_result", "ai_advice_detailed", "ai_advice_brief", "user_question", "demand_text", "advice_version"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

should_analyze = analyze_btn or st.session_state.get('pending_analysis', False)

if should_analyze and user_question:
    st.session_state["user_question"] = user_question
    if 'pending_analysis' in st.session_state:
        del st.session_state['pending_analysis']
    
    try:
        with st.spinner("🔍 DPU正在分析需求优先级..."):
            from core.engine import DemandPotentialEngine
            from core.config import DPUConfig

            if 'engine' not in st.session_state:
                llm_provider = st.session_state.get('llm_provider', 'ollama')
                llm_config = {}

                if llm_provider == 'tongyi':
                    llm_config['model'] = st.session_state.get('tongyi_model', 'qwen-plus')
                elif llm_provider == 'deepseek':
                    llm_config['model'] = 'deepseek-chat'
                elif llm_provider == 'ollama':
                    llm_config['model'] = st.session_state.get('ollama_model', 'llama3.2')
                    llm_config['base_url'] = st.session_state.get('ollama_base_url', 'http://localhost:11434')

                st.session_state.engine = DemandPotentialEngine(DPUConfig(), llm_provider=llm_provider, llm_config=llm_config)

            output = st.session_state.engine.process(user_question)

            demand_text = "\n".join([
                f"{i+1}. {item['need']} (势能: {item['potential']:.4f}, 层级: {item['layer']})"
                for i, item in enumerate(output.demand_ranking[:6])
            ])
            
            top_demand = output.demand_ranking[0]['need'] if output.demand_ranking else "未知需求"
            top_potential = output.demand_ranking[0]['potential'] if output.demand_ranking else 0
            
            st.session_state["analysis_result"] = output
            st.session_state["demand_text"] = demand_text
            st.session_state["top_demand"] = top_demand
            st.session_state["top_potential"] = top_potential

            llm_client, error = get_llm_client(provider, api_key, model, base_url if 'base_url' in locals() else "http://localhost:11434")
            
            if not error:
                version_map = {"🎯 简短版": "brief", "📋 详细版": "detailed"}
                target_version = version_map[selected_version]
                
                with st.spinner(f"🤖 AI正在生成{'简短' if target_version == 'brief' else '详细'}建议..."):
                    if target_version == 'brief':
                        advice = generate_advice_with_llm(
                            user_question, demand_text, llm_client, temperature, target_version,
                            top_demand=top_demand, top_potential=top_potential
                        )
                        st.session_state["ai_advice_brief"] = advice
                    else:
                        advice = generate_advice_with_llm(user_question, demand_text, llm_client, temperature, target_version)
                        st.session_state["ai_advice_detailed"] = advice
            else:
                st.warning(f"LLM客户端初始化失败，将跳过AI建议生成：{error}")
    except Exception as e:
        st.error(f"分析失败：{str(e)}")

elif analyze_btn and not user_question:
    st.warning("⚠️ 请先输入您的问题")


if st.session_state.get("analysis_result") is not None:
    output = st.session_state["analysis_result"]
    demand_text = st.session_state["demand_text"]
    user_question = st.session_state["user_question"]

    st.success("✅ DPU分析完成！")
    st.markdown("---")
    st.markdown("### 📊 需求优先级分析结果")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("识别需求", output.total_active_needs)
    with col2:
        st.metric("活跃需求", len(output.demand_ranking))
    with col3:
        st.metric("冲突检测", len(output.conflicts))

    for i, item in enumerate(output.demand_ranking[:6]):
        rank = i + 1
        need = item['need']
        potential = item['potential']
        layer = item['layer']

        if rank <= 2:
            color = "🔴"
            bg_color = "#ffebee"
            border_color = "#f44336"
        elif rank <= 4:
            color = "🟡"
            bg_color = "#fff8e1"
            border_color = "#ffc107"
        else:
            color = "🟢"
            bg_color = "#e8f5e9"
            border_color = "#4caf50"

        st.markdown(f"""
        <div style="background-color: {bg_color}; padding: 10px; margin: 5px 0; border-radius: 5px; border-left: 4px solid {border_color}">
            {color} <b>#{rank}</b> {need}<br>
            <small>势能: {potential:.4f} | 层级: {layer}</small>
        </div>
        """, unsafe_allow_html=True)

    if output.conflicts:
        st.markdown("#### ⚡ 需求冲突")
        for c in output.conflicts[:2]:
            st.warning(f"**{c['need_a']}** vs **{c['need_b']}** → {c['action']}")

    llm_client, error = get_llm_client(provider, api_key, model, base_url if 'base_url' in locals() else "http://localhost:11434")

    if error:
        st.markdown("---")
        st.error(error)
        st.markdown("""
        ### 🔗 请先在左侧配置LLM

        **获取API Key：**
        - [通义千问 通义百炼](https://bailian.console.aliyun.com)
        - [DeepSeek 开放平台](https://platform.deepseek.com)
        - [Ollama 本地模型](https://ollama.com)（免费）
        """)
    else:
        st.markdown("---")
        st.markdown("### 💡 AI执行建议")
        
        if st.session_state["advice_version"] == "🎯 简短版":
            if st.session_state.get("ai_advice_brief") is None:
                with st.spinner("🤖 AI正在生成简短建议..."):
                    top_demand = st.session_state.get("top_demand", "未知需求")
                    top_potential = st.session_state.get("top_potential", 0)
                    advice = generate_advice_with_llm(
                        user_question, demand_text, llm_client, temperature, "brief",
                        top_demand=top_demand, top_potential=top_potential
                    )
                    st.session_state["ai_advice_brief"] = advice
            st.markdown(st.session_state["ai_advice_brief"])
        else:
            if st.session_state.get("ai_advice_detailed") is None:
                with st.spinner("🤖 AI正在生成详细建议..."):
                    advice = generate_advice_with_llm(user_question, demand_text, llm_client, temperature, "detailed")
                    st.session_state["ai_advice_detailed"] = advice
            
            detailed_advice = st.session_state["ai_advice_detailed"]
            st.caption(f"内容长度：{len(detailed_advice)} 字符")
            
            with st.container(height=800):
                st.markdown(detailed_advice)


st.markdown("---")
st.markdown("### � 示例输入参考")
st.markdown("你可以尝试输入以下场景来体验DPU的需求分析能力：")

examples = [
    ("🏃 工作生活平衡", "我最近工作压力很大，经常加班到很晚，但我觉得这样下去身体会出问题，而且也没什么时间陪家人"),
    ("💼 职业选择困惑", "我现在有两个工作机会，一个工资高但要经常出差，另一个工资低一些但是稳定，我应该怎么选"),
    ("👥 人际关系困扰", "我有个好朋友最近总是向我抱怨工作，但我们自己也有矛盾，我觉得很累但又不好意思拒绝"),
]

for title, example in examples:
    st.markdown(f"**{title}**")
    st.code(example, language=None)

st.markdown("<br><br>", unsafe_allow_html=True)

if st.button("🔄 重新分析", key="restart_btn", type="secondary", use_container_width=False):
    for key in ["analysis_result", "ai_advice_detailed", "ai_advice_brief", "user_question", "demand_text", "pending_example", "advice_version", "top_demand", "top_potential"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

st.markdown("""
<script>
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(function() {
        const textarea = document.querySelector('textarea[aria-label="请输入你的问题或困惑..."]');
        if (textarea) {
            textarea.focus();
            textarea.select();
        }
    }, 100);
});
</script>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")
