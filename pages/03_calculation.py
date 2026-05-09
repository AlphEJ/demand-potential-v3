"""势能计算页面"""
import streamlit as st
import pandas as pd
import numpy as np
import sys
import os

# 尝试导入plotly，如果失败则设置标志
try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="势能计算 - 需求势能3.0",
    page_icon="📊",
    layout="wide",
)

st.markdown("## 📊 势能计算详情")
st.markdown("查看DPU的详细计算过程和12×12关联矩阵")

st.markdown("### 📋 12维需求定义")

from core.demands import NeedMeta

needs_data = []
for i in range(12):
    needs_data.append({
        "编号": f"D{i+1}",
        "名称": NeedMeta.get_name(i),
        "英文": NeedMeta.get_name_en(i),
        "层级": NeedMeta.get_layer(i).name_cn,
        "描述": NeedMeta.get_description(i)[:40] + "...",
    })

df_needs = pd.DataFrame(needs_data)
st.dataframe(df_needs, use_container_width=True, hide_index=True)

st.markdown("### 🔢 12×12 需求关联矩阵")

from core.matrix import AssociationMatrix

matrix = AssociationMatrix()
matrix_data = matrix.get_matrix_data()

labels = [
    "生理生存", "安全稳定", "社交归属", "情感陪伴",
    "尊重认可", "认知求知", "审美价值", "自我实现",
    "自由掌控", "公平公正", "成长进阶", "秩序规整"
]

if HAS_PLOTLY:
    fig = go.Figure(data=go.Heatmap(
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

    fig.update_layout(
        title='需求关联热力图',
        xaxis_title='需求',
        yaxis_title='需求',
        width=800,
        height=600,
        font=dict(size=11)
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    df_matrix = pd.DataFrame(
        matrix_data,
        columns=[f"D{i+1}" for i in range(12)],
        index=[f"D{i+1}" for i in range(12)]
    )
    st.dataframe(
        df_matrix.style.background_gradient(cmap='RdYlBu_r', axis=None, vmin=-1, vmax=1),
        use_container_width=True
    )

st.markdown("""
<small>💡 **矩阵阅读指南**：
- 横轴和纵轴交叉的单元格表示两个需求间的关联度
- 例如：D1(生理生存) 和 D2(安全稳定) 交叉处为 0.85，表示强正相关
</small>
""", unsafe_allow_html=True)

st.markdown("### 🎨 热力图颜色说明")
st.markdown("""
| 颜色 | 数值范围 | 含义 |
|------|----------|------|
| 🔴 深红 | -1.0 ~ -0.5 | 强排斥：两个需求相互冲突，难以同时满足 |
| 🟠 浅红 | -0.5 ~ 0 | 弱排斥：两个需求有一定冲突 |
| ⚪ 白色 | 0 | 无关联：两个需求相互独立 |
| 🔷 浅蓝 | 0 ~ 0.5 | 弱促进：两个需求有一定互补 |
| 🔷 深蓝 | 0.5 ~ 1.0 | 强促进：两个需求高度互补，相互增强 |
""")

st.markdown("---")
st.markdown("### 🧮 势能计算公式")

st.markdown("""
**第1步：意图门控 (Intent Gate)**
```python
if Intent < 0.3:
    需求被过滤（无效）
```
过滤掉意图不明确的需求，避免干扰决策。


---

**第2步：基础势能 P_base**
```python
P_base = Level_factor × (w2×(E×I) + w3×(1-R) + w4×Intent_Gate) + w1×Level
```


| 参数 | 默认值 | 说明 |
|------|--------|------|
| w1 | 0.35 | 层级权重（独立加法项） |
| w2 | 0.30 | 紧急×重要耦合 |
| w3 | 0.20 | 资源依赖反向 |
| w4 | 0.15 | 意图门控 |


**关键设计**：w1×Level 是独立加法项，确保底层需求不会被高层需求轻易超越。


---


**第3步：耦合势能 P_couple**
```python
P_couple = P_base × max(0.1, 1 + Corr_avg - |Excl_max|)
```


| 参数 | 说明 |
|------|------|
| Corr_avg | 与活跃需求的平均关联度 |
| Excl_max | 最大互斥度（最负的关联） |
| max(0.1, ...) | 保底机制，防止过度衰减 |


---


**第4步：最终势能 P_final**
```python
P_final = max(0, P_couple × (1-Decay) × (1-0.5×Load) + T×ΔP)
```


| 参数 | 说明 |
|------|------|
| (1-Decay) | 自然衰减，时间越久越弱 |
| (1-0.5×Load) | 负载影响，系统越忙越弱 |
| T×ΔP | 老化增益，等待越久优先级补偿 |
""")

st.markdown("---")
st.markdown("### 📉 层级压制机制")

st.markdown("""
**触发条件**：当底层需求（生理/安全）平均激活度 > 0.7 时


**压制规则**：高层需求的势能按 0.6^n 衰减（n为层数差）


| 层数差 | 压制系数 | 效果 |
|--------|----------|------|
| +1层 | 0.6¹ = 0.60 | 保留60%势能 |
| +2层 | 0.6² = 0.36 | 保留36%势能 |
| +3层 | 0.6³ = 0.22 | 保留22%势能 |
| +4层 | 0.6⁴ = 0.13 | 保留13%势能 |


**设计原理**：当人处于饥饿、恐惧等底层需求强烈状态时，高层次的追求（梦想、自我实现）会被暂时抑制。
""")

st.markdown("---")
st.markdown("### ⚡ 三层冲突仲裁")

st.markdown("""
当两个需求相互排斥时，按以下优先级仲裁：


| 仲裁层 | 规则 | 说明 |
|--------|------|------|
| 第1层 | 层级仲裁 | 底层需求优先（生理 > 安全 > 社交...） |
| 第2层 | 势能仲裁 | P_final高者优先 |
| 第3层 | 等待仲裁 | 等待时间长者优先（防止饥饿） |


**仲裁示例**：
- "自由掌控" vs "秩序规整" → 自由优先（均为L4，但自由权重更高）
- "生理生存" vs "安全稳定" → 安全优先（层级相同，势能高的优先）
""")

st.sidebar.markdown("---")
st.sidebar.markdown("**DPU v3.0**")
st.sidebar.markdown("AI智能体价值判断与需求调度处理器")
