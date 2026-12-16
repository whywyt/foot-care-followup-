"""愈合趋势分析。

基于多次随访的创面面积序列，计算面积变化率并用最小二乘法拟合趋势，
输出恶化 / 平台 / 改善的判定结果。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Iterable, Sequence

from .record import FollowUpRecord


class TrendDirection(Enum):
    """愈合趋势方向。"""

    IMPROVING = "改善"
    STABLE = "平台"
    WORSENING = "恶化"
    INSUFFICIENT = "数据不足"


@dataclass
class TrendResult:
    """趋势分析结果。"""

    direction: TrendDirection
    area_change_ratio: float
    slope_per_day: float
    first_area_cm2: float
    last_area_cm2: float
    record_count: int

    def summary(self) -> str:
        """生成人类可读的趋势摘要。"""
        if self.direction == TrendDirection.INSUFFICIENT:
            return f"数据不足（仅 {self.record_count} 条记录，至少需要 3 条）"
        return (
            f"趋势{self.direction.value}：面积 {self.first_area_cm2:.2f} → "
            f"{self.last_area_cm2:.2f} cm²（变化 {self.area_change_ratio:+.1%}），"
            f"日均斜率 {self.slope_per_day:+.4f} cm²/天"
        )


class TrendAnalyzer:
    """随访愈合趋势分析器。

    参数:
        improvement_ratio: 面积下降超过该比例判定为改善（负数）。
        worsening_ratio: 面积上升超过该比例判定为恶化（正数）。
        min_records: 趋势分析所需的最少记录数。
    """

    def __init__(
        self,
        improvement_ratio: float = -0.15,
        worsening_ratio: float = 0.10,
        min_records: int = 3,
    ) -> None:
        self.improvement_ratio = improvement_ratio
        self.worsening_ratio = worsening_ratio
        self.min_records = min_records

    def analyze(self, records: Iterable[FollowUpRecord]) -> TrendResult:
        """分析随访记录序列的愈合趋势。"""
        ordered: Sequence[FollowUpRecord] = sorted(
            records, key=lambda r: r.visit_date
        )
        count = len(ordered)

        if count == 0:
            return TrendResult(
                direction=TrendDirection.INSUFFICIENT,
                area_change_ratio=0.0,
                slope_per_day=0.0,
                first_area_cm2=0.0,
                last_area_cm2=0.0,
                record_count=0,
            )

        first_area = ordered[0].wound_area_cm2
        last_area = ordered[-1].wound_area_cm2
        slope = self._linear_slope(ordered)

        if count < self.min_records:
            return TrendResult(
                direction=TrendDirection.INSUFFICIENT,
                area_change_ratio=self._ratio(first_area, last_area),
                slope_per_day=slope,
                first_area_cm2=first_area,
                last_area_cm2=last_area,
                record_count=count,
            )

        ratio = self._ratio(first_area, last_area)
        if ratio <= self.improvement_ratio:
            direction = TrendDirection.IMPROVING
        elif ratio >= self.worsening_ratio:
            direction = TrendDirection.WORSENING
        else:
            direction = TrendDirection.STABLE

        return TrendResult(
            direction=direction,
            area_change_ratio=ratio,
            slope_per_day=slope,
            first_area_cm2=first_area,
            last_area_cm2=last_area,
            record_count=count,
        )

    @staticmethod
    def _ratio(first: float, last: float) -> float:
        if first == 0:
            return 0.0
        return (last - first) / first

    @staticmethod
    def _linear_slope(records: Sequence[FollowUpRecord]) -> float:
        """按距首诊天数对面积做最小二乘线性拟合，返回斜率。"""
        if len(records) < 2:
            return 0.0
        origin: date = records[0].visit_date
        xs = [(r.visit_date - origin).days for r in records]
        ys = [r.wound_area_cm2 for r in records]
        n = len(xs)
        mean_x = sum(xs) / n
        mean_y = sum(ys) / n
        numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
        denominator = sum((x - mean_x) ** 2 for x in xs)
        if denominator == 0:
            return 0.0
        return numerator / denominator
