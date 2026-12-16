"""随访记录数据模型。"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date
from typing import Any


@dataclass
class FollowUpRecord:
    """一次糖尿病足溃疡随访记录。

    属性:
        visit_date: 随访日期。
        wound_area_cm2: 创面面积（平方厘米）。
        wagner_grade: Wagner 分级（0-5）。
        depth_mm: 创面深度（毫米）。
        has_infection: 是否合并感染。
        note: 备注。
    """

    visit_date: date
    wound_area_cm2: float
    wagner_grade: int
    depth_mm: float = 0.0
    has_infection: bool = False
    note: str = ""

    def __post_init__(self) -> None:
        if not 0 <= self.wagner_grade <= 5:
            raise ValueError("wagner_grade 必须在 0-5 之间")
        if self.wound_area_cm2 < 0:
            raise ValueError("wound_area_cm2 不能为负数")

    def to_dict(self) -> dict[str, Any]:
        """转换为可序列化字典（日期转字符串）。"""
        data = asdict(self)
        data["visit_date"] = self.visit_date.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FollowUpRecord":
        """从字典构建记录。"""
        raw_date = data["visit_date"]
        if isinstance(raw_date, str):
            raw_date = date.fromisoformat(raw_date)
        return cls(
            visit_date=raw_date,
            wound_area_cm2=float(data["wound_area_cm2"]),
            wagner_grade=int(data["wagner_grade"]),
            depth_mm=float(data.get("depth_mm", 0.0)),
            has_infection=bool(data.get("has_infection", False)),
            note=str(data.get("note", "")),
        )
