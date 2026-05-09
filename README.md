# 需求势能3.0 - DPU (Demand Processing Unit)

AI智能体价值判断与需求调度处理器

## 🎯 项目简介

**需求势能3.0** 是一个基于**马斯洛需求层次理论**的AI价值判断引擎。

它解决了当前AI Agent的一个核心问题：**知道什么对人类更重要**。

当用户说"我饿了，但明天有个重要面试"时，DPU能够：
- 识别出"生理生存"和"安全稳定"两个需求
- 根据马斯洛层级，判断"先吃饭"优先级更高
- 给出合理的执行建议

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动应用

```bash
python run.py
```

访问 http://localhost:8501

### 3. 运行测试

```bash
python run.py test
```

## 📁 项目结构

```
demand_potential_v3/
├── main.py                  # 主入口（中文导航定义）
├── home.py                  # 首页内容
│
├── pages/                   # Streamlit多页面
│   ├── 02_understanding.py  # 💬 智能理解
│   ├── 03_calculation.py    # 📊 势能计算
│   ├── 04_architecture.py   # 🔧 系统架构
│   ├── 05_config.py         # ⚙️ 模型配置
│   ├── 06_ai_advice.py      # 💡 智能建议生成
│   ├── 07_agent.py          # 🤖 智能体执行
│   └── __init__.py          # Python包初始化
│
├── core/                    # 🔒 核心算法层（已黑盒）
│   ├── __init__.py          # 包初始化
│   ├── config.cp3XX-win_amd64.pyd       # 🔒 全局配置参数
│   ├── demands.cp3XX-win_amd64.pyd      # 🔒 12维需求定义
│   ├── matrix.cp3XX-win_amd64.pyd       # 🔒 12×12关联矩阵
│   ├── potential.cp3XX-win_amd64.pyd    # 🔒 4步势能计算
│   ├── suppression.cp3XX-win_amd64.pyd  # 🔒 层级压制机制
│   ├── conflict.cp3XX-win_amd64.pyd     # 🔒 冲突仲裁
│   └── engine.cp3XX-win_amd64.pyd      # 🔒 DPU主引擎
│
├── llm_client/              # LLM客户端层
│   ├── base.py              # 客户端基类
│   ├── tongyi.py            # 通义千问接口
│   ├── deepseek.py          # DeepSeek接口
│   ├── ollama.py            # Ollama本地接口
│   ├── openclaw.py          # OpenClaw执行接口
│   ├── factory.py           # 客户端工厂
│   └── __init__.py         # Python包初始化
│
├── run.py                   # 启动脚本
└── requirements.txt         # 依赖清单
```

> 🔒 **注意**：core 目录下的核心算法已编译为二进制 .pyd 文件，源代码已黑盒化保护。

## 🧮 核心算法

### 12维需求体系

| 编号 | 名称 | 层级 | 描述 |
|------|------|------|------|
| D1 | 生理生存 | L0 | 饮食、睡眠、健康 |
| D2 | 安全稳定 | L1 | 安全、稳定、财务 |
| D3 | 社交归属 | L2 | 朋友、群体、归属感 |
| D4 | 情感陪伴 | L2 | 陪伴、情感、温暖 |
| D5 | 尊重认可 | L3 | 尊重、地位、成就 |
| D6 | 认知求知 | L3 | 学习、知识、探索 |
| D7 | 审美价值 | L4 | 美感、品质、和谐 |
| D8 | 自我实现 | L4 | 理想、创造、潜能 |
| D9 | 自由掌控 | L4 | 自主、控制、独立 |
| D10 | 公平公正 | L4 | 公平、正义、权益 |
| D11 | 成长进阶 | L4 | 成长、进步、挑战 |
| D12 | 秩序规整 | L4 | 秩序、计划、条理 |

### 4步势能计算

1. **意图门控**: Intent < 0.3 的需求被过滤
2. **基础势能**: `P_base = Level_factor × (w2×(E×I) + w3×(1-R) + w4×Intent_Gate) + w1×Level`
3. **耦合势能**: `P_couple = P_base × max(0.1, 1 + Corr_avg - |Excl_max|)`
4. **最终势能**: `P_final = max(0, P_couple × (1-Decay) × (1-0.5×Load) + T×ΔP)`

### 层级压制机制

当底层需求平均激活度 > 0.7 时，高层需求被压制：
- +1层: 0.6¹ = 0.60
- +2层: 0.6² = 0.36
- +3层: 0.6³ = 0.216
- +4层: 0.6⁴ = 0.130

## 🤖 LLM配置

支持四种大模型/执行器：

1. **Ollama** (本地免费)
   - 安装: https://ollama.com
   - 模型: `ollama pull llama3.2`

2. **通义千问** (阿里云)
   - 获取API Key: https://dashscope.aliyun.com

3. **DeepSeek**
   - 获取API Key: https://platform.deepseek.com

4. **OpenClaw** (本地执行引擎)
   - 安装: `pip install openclaw`
   - 启动: `openclaw gateway --port 18791 --token DpU3xk9mR7wQ2nB5vF8jL4nY6tC`
   - 用于智能体执行页面，支持浏览器控制和任务执行
   - 配置文件: `config.json`（存储连接地址和Token）

## 📄 许可证

MIT License

## 👤 作者

需求驱动主义创始人
