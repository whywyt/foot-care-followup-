"""Wagner 分级辅助逻辑。

根据溃疡的深度、感染、骨髓炎与坏疽等临床特征，给出 Wagner 0-5 级辅助建议。
本模块为规则驱动的可解释辅助层，可与 YOLO 检测结果结合使用。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class WagnerGrade(IntEnum):
    """Wagner 糖尿病足溃疡分级。"""

    GRADE_0 = 0  # 皮肤完整，无开放溃疡
    GRADE_1 = 1  # 浅表溃疡
    GRADE_2 = 2  # 深部溃疡，累及肌腱/骨/关节囊
    GRADE_3 = 3  # 深部溃疡伴感染/脓肿/骨髓炎
    GRADE_4 = 4  # 局部坏疽
    GRADE_5 = 5  # 广泛坏疽

    def description(self) -> str:
        """返回该级别的中文临床描述。"""
        return _DESCRIPTIONS[self.value]


_DESCRIPTIONS = {
    0: "皮肤完整，无开放性溃疡，可有高危足体征",
    1: "浅表溃疡，未累及深层组织",
    2: "深部溃疡，累及肌腱、骨或关节囊",
    3: "深部溃疡伴脓肿、骨髓炎或明显感染",
    4: "局部坏疽（前足或趾部）",
    5: "广泛坏疽（累及全足）",
}


@dataclass
class UlcerFeatures:
    """用于分级的溃疡特征。"""

    has_ulcer: bool = True
    depth_mm: float = 0.0
    has_infection: bool = False
    has_osteomyelitis: bool = False
    has_gangrene: bool = False
    gangrene_extensive: bool = False


def grade_ulcer(
    features: UlcerFeatures,
    shallow_depth_mm: float = 2.0,
    deep_depth_mm: float = 5.0,
) -> tuple[WagnerGrade, str]:
    """根据临床特征返回 (辅助分级, 判定依据)。

    参数:
        features: 溃疡临床特征。
        shallow_depth_mm: 浅表与深部的深度分界（毫米）。
        deep_depth_mm: 深部溃疡的深度参考阈值（毫米）。
    """
    if not features.has_ulcer:
        return WagnerGrade.GRADE_0, "未见开放性溃疡，判定为 0 级"

    if features.has_gangrene:
        if features.gangrene_extensive:
            return WagnerGrade.GRADE_5, "存在广泛坏疽，判定为 5 级"
        return WagnerGrade.GRADE_4, "存在局部坏疽，判定为 4 级"

    if features.has_osteomyelitis:
        return WagnerGrade.GRADE_3, "合并骨髓炎，判定为 3 级"

    if features.has_infection and features.depth_mm >= shallow_depth_mm:
        return WagnerGrade.GRADE_3, "深部溃疡合并感染，判定为 3 级"

    if features.depth_mm >= deep_depth_mm or features.has_infection:
        return WagnerGrade.GRADE_2, "深部溃疡或伴感染，判定为 2 级"

    return WagnerGrade.GRADE_1, "浅表溃疡，未累及深层组织，判定为 1 级"
