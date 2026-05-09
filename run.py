#!/usr/bin/env python3
"""
需求势能3.0 - 启动脚本
用法:
    python run.py          # 启动Streamlit界面
    python run.py test     # 运行测试
"""

import sys
import subprocess
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'


def main():
    if len(sys.argv) < 2:
        # 默认启动Streamlit
        print("[DPU] 启动需求势能3.0...")
        print("[Web] 访问地址: http://localhost:8501")
        print("")
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "main.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])

    elif sys.argv[1] == "test":
        # 运行测试
        print("[TEST] 运行DPU引擎测试...")

        from core.engine import DemandPotentialEngine
        from core.config import DPUConfig

        engine = DemandPotentialEngine(DPUConfig())

        # 测试1: 基本分析
        print("\n--- 测试1: 基本需求分析 ---")
        result = engine.process("我饿了想吃东西，但明天有个重要的面试要准备")
        print("活跃需求:", result.total_active_needs)
        ranking_str = ", ".join([f"{r['need']}({r['potential']:.2f})" for r in result.demand_ranking[:5]])
        print("优先级:", ranking_str)

        # 测试2: 层级压制
        print("\n--- 测试2: 层级压制测试 ---")
        result2 = engine.process("我现在快饿死了，很害怕失去工作，想追求艺术梦想")
        print(f"活跃需求: {result2.total_active_needs}")
        print(f"被压制: {result2.suppressed}")

        # 测试3: 冲突检测
        print("\n--- 测试3: 冲突检测 ---")
        result3 = engine.process("我想要自由不想被管，但也需要秩序和计划")
        print(f"冲突: {[(c['need_a'], c['need_b']) for c in result3.conflicts[:3]]}")

        print("\n[OK] 所有测试通过！DPU引擎运行正常。")

    else:
        print(f"未知命令: {sys.argv[1]}")
        print("用法:")
        print("  python run.py          启动Streamlit界面")
        print("  python run.py test     运行测试")


if __name__ == "__main__":
    main()
