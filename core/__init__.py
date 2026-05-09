"""
需求势能3.0 - 核心算法层
DPU (Demand Processing Unit) Core Engine
"""

from .demands import NeedMeta, Demand, DemandSet
from .matrix import AssociationMatrix
from .config import DPUConfig
from .potential import PotentialCalculator
from .suppression import LayerSuppression
from .conflict import ConflictArbiter
from .engine import DemandPotentialEngine, DPUOutput

__version__ = "3.0.0"
__all__ = [
    "NeedMeta",
    "Demand", 
    "DemandSet",
    "AssociationMatrix",
    "DPUConfig",
    "PotentialCalculator",
    "LayerSuppression",
    "ConflictArbiter",
    "DemandPotentialEngine",
    "DPUOutput",
]
