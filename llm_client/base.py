"""
LLM客户端基类
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class LLMResponse:
    """LLM响应结构"""
    content: str
    model: str
    usage: Optional[Dict] = None
    error: Optional[str] = None
    
    @property
    def is_success(self) -> bool:
        return self.error is None


class LLMClient(ABC):
    """LLM客户端抽象基类"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, **kwargs):
        self.api_key = api_key
        self.base_url = base_url
        self.config = kwargs
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> LLMResponse:
        """生成文本"""
        pass
    
    @abstractmethod
    def get_model_name(self) -> str:
        """获取模型名称"""
        pass
    
    def analyze_demand(self, user_input: str) -> Dict[str, Any]:
        """
        分析用户需求（DPU专用）
        返回12维需求的激活情况
        """
        system_prompt = """【注意】DPU = Demand Processing Unit（需求处理单元），是基于心理学的AI引擎，不是硬件。

你是一个需求分析专家。请分析用户的输入，判断其中涉及了哪些需求。

可用需求列表（D1-D12）：
D1: 生理生存 - 饮食、睡眠、健康
D2: 安全稳定 - 安全、稳定、财务
D3: 社交归属 - 朋友、群体、归属感
D4: 情感陪伴 - 陪伴、情感、温暖
D5: 尊重认可 - 尊重、地位、成就
D6: 认知求知 - 学习、知识、探索
D7: 审美价值 - 美感、品质、和谐
D8: 自我实现 - 理想、创造、潜能
D9: 自由掌控 - 自主、控制、独立
D10: 公平公正 - 公平、正义、权益
D11: 成长进阶 - 成长、进步、挑战
D12: 秩序规整 - 秩序、计划、条理

请按以下JSON格式输出：
{
    "needs": [
        {
            "id": 0-11,
            "urgency": 0-1,
            "importance": 0-1,
            "resource_dep": 0-1,
            "intent": 0-1,
            "reason": "为什么激活这个需求"
        }
    ]
}

只输出涉及的需求，不要输出无关需求。"""

        response = self.generate(user_input, system_prompt=system_prompt, temperature=0.3)
        
        if not response.is_success:
            return {"error": response.error, "needs": []}
        
        # 解析JSON响应
        import json
        import re
        
        try:
            # 提取JSON
            json_match = re.search(r'\{[\s\S]*\}', response.content)
            if json_match:
                data = json.loads(json_match.group())
                return data
            else:
                return {"error": "无法解析响应", "needs": []}
        except Exception as e:
            return {"error": str(e), "needs": []}
