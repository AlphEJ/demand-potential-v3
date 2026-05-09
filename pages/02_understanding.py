"""智能理解页面"""
import streamlit as st
import sys
import os
import pandas as pd

# 尝试导入plotly，如果失败则设置标志
try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="智能理解 - 需求势能3.0",
    page_icon="💬",
    layout="wide",
)

st.markdown("## 💬 智能理解")
st.markdown("输入你的困扰，DPU帮你分析需求优先级")

if 'engine' not in st.session_state:
    try:
        from core.engine import DemandPotentialEngine
        from core.config import DPUConfig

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
    except Exception as e:
        st.error(f"初始化引擎失败：{str(e)}")
        st.stop()

col0, col1 = st.columns([4, 1])
with col0:
    user_input = st.text_area(
        "请输入你的问题或困扰：",
        placeholder="例如：我饿了想吃东西，但明天有个重要的面试要准备...",
        height=100
    )
with col1:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 重新加载引擎", use_container_width=True):
        st.session_state.pop('engine', None)
        st.rerun()

col1, col2 = st.columns([1, 5])
with col1:
    analyze_btn = st.button("🔍 开始分析", type="primary", use_container_width=True)

if analyze_btn and user_input.strip():
    try:
        with st.spinner("DPU正在分析你的需求..."):
            output = st.session_state.engine.process(user_input)

            st.markdown("---")
            st.markdown("### 📊 分析结果")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("活跃需求数", output.total_active_needs)
            with col2:
                st.metric("被压制需求", len(output.suppressed))
            with col3:
                st.metric("冲突对数", len(output.conflicts))

            st.markdown("#### 🎯 需求优先级排序")

            for item in output.demand_ranking[:8]:
                rank = item['rank']
                need = item['need']
                potential = item['potential']
                layer = item['layer']
                suppressed = item.get('suppressed', False)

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

                suppressed_tag = " [已压制]" if suppressed else ""

                st.markdown(f"""
                <div style="background-color: {bg_color}; padding: 10px; margin: 5px 0; border-radius: 5px; border-left: 4px solid {border_color}">
                    {color} <b>#{rank}</b> {need}{suppressed_tag}<br>
                    <small>势能: {potential:.4f} | 层级: {layer}</small>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")
            
            if HAS_PLOTLY:
                st.markdown("#### 📊 优先级对比条形图")
                
                needs_data = []
                colors = []
                for item in output.demand_ranking[:6]:
                    needs_data.append(item)
                    layer = item['layer']
                    if '生理' in layer or '生存' in layer:
                        colors.append('#f44336')
                    elif '安全' in layer:
                        colors.append('#ff9800')
                    elif '社交' in layer or '情感' in layer or '归属' in layer:
                        colors.append('#4caf50')
                    elif '尊重' in layer or '自我' in layer or '认知' in layer:
                        colors.append('#2196f3')
                    else:
                        colors.append('#9c27b0')
                
                fig_bar = go.Figure(go.Bar(
                    x=[item['potential'] for item in needs_data],
                    y=[f"#{i+1} {item['need']}" for i, item in enumerate(needs_data)],
                    orientation='h',
                    marker_color=colors,
                    text=[f"{item['potential']:.4f}" for item in needs_data],
                    textposition='auto'
                ))
                
                fig_bar.update_layout(
                    title='需求优先级对比',
                    xaxis_title='势能值',
                    yaxis_title='需求',
                    height=300,
                    margin=dict(l=0, r=0, t=40, b=0)
                )
                
                st.plotly_chart(fig_bar, use_container_width=True)

                st.markdown("---")
                
                tab1, tab2 = st.tabs(["📈 马斯洛五层雷达图", "🔥 12×12 关联热力图"])
                
                with tab1:
                    layer_mapping = {
                        '生理层': 0,
                        '安全层': 1,
                        '社交归属层': 2,
                        '尊重层': 3,
                        '自我实现层': 4,
                    }
                    
                    layer_names = ['生理层', '安全层', '社交归属层', '尊重层', '自我实现层']
                    layer_potentials = [0.0, 0.0, 0.0, 0.0, 0.0]
                    layer_counts = [0, 0, 0, 0, 0]
                    
                    for item in output.demand_ranking:
                        layer = item['layer']
                        potential = item['potential']
                        layer_idx = layer_mapping.get(layer, 4)
                        layer_potentials[layer_idx] += potential
                        layer_counts[layer_idx] += 1
                    
                    for i in range(5):
                        if layer_counts[i] > 0:
                            layer_potentials[i] = layer_potentials[i] / layer_counts[i]
                    
                    fig_radar = go.Figure()
                    fig_radar.add_trace(go.Scatterpolar(
                        r=layer_potentials,
                        theta=layer_names,
                        fill='toself',
                        name='需求分布',
                        line_color='#2196f3',
                        fillcolor='rgba(33, 150, 243, 0.3)'
                    ))
                    
                    fig_radar.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True,
                                range=[0, max(layer_potentials) * 1.2]
                            )
                        ),
                        title='马斯洛五层需求分布',
                        height=400
                    )
                    
                    st.plotly_chart(fig_radar, use_container_width=True)
            
                with tab2:
                    from core.matrix import AssociationMatrix
                    matrix = AssociationMatrix()
                    matrix_data = matrix.get_matrix_data()
                    
                    labels = [
                        "生理生存", "安全稳定", "社交归属", "情感陪伴",
                        "尊重认可", "认知求知", "审美价值", "自我实现",
                        "自由掌控", "公平公正", "成长进阶", "秩序规整"
                    ]
                    
                    fig_heatmap = go.Figure(data=go.Heatmap(
                        z=matrix_data,
                        x=labels,
                        y=labels,
                        colorscale='RdBu_r',
                        zmin=-1,
                        zmax=1,
                        text=matrix_data.round(2),
                        texttemplate='%{text}',
                        hoverongaps=False,
                        colorbar=dict(
                            title='关联度',
                            tickvals=[-1, -0.5, 0, 0.5, 1],
                            ticktext=['-1 (强排斥)', '-0.5', '0', '0.5', '1 (强促进)']
                        )
                    ))
                    
                    fig_heatmap.update_layout(
                        title='需求关联热力图',
                        xaxis_title='需求',
                        yaxis_title='需求',
                        width=800,
                        height=600,
                        font=dict(size=11)
                    )
                    
                    st.plotly_chart(fig_heatmap, use_container_width=True)
            else:
                st.markdown("#### 📊 优先级数据")
                df = pd.DataFrame(output.demand_ranking[:6])
                st.dataframe(df[['rank', 'need', 'potential', 'layer']], use_container_width=True)

            if output.conflicts:
                st.markdown("#### ⚡ 需求冲突")
                for c in output.conflicts[:3]:
                    st.warning(f"**{c['need_a']}** vs **{c['need_b']}** → {c['action']}")

            if output.action_order:
                st.markdown("#### ✅ 建议行动")
                for i, action in enumerate(output.action_order[:3], 1):
                    st.success(f"{i}. {action}")
    except Exception as e:
        st.error(f"分析失败：{str(e)}")

st.markdown("---")
st.markdown("### 💡 示例输入参考")
st.markdown("你可以尝试输入以下场景来体验DPU的需求分析能力：")

examples = [
    ("🍽️ 生理 vs 🎯 未来规划", "我饿了想吃东西，但明天有个重要的面试要准备"),
    ("😰 底层压制高层", "我现在快饿死了，很害怕失去工作，想追求艺术梦想"),
    ("⚖️ 自由 vs 秩序冲突", "我想要自由不想被管，但也需要秩序和计划"),
    ("📚 成长 vs 时间", "我想学习新技能提升自己，但工作太忙没时间"),
    ("💕 社交 vs 任务", "我感到孤独寂寞，需要朋友陪伴，但又要准备考试"),
]

for title, example in examples:
    st.markdown(f"**{title}**")
    st.code(example, language=None)

st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")
