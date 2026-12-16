"""端到端演示：使用模拟随访数据展示分级与趋势分析流程。

无需真实模型或权重即可运行：

    python examples/demo.py
"""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

# 将项目根目录加入 sys.path，保证从任意位置运行都能导入 src
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.detection import UlcerFeatures, grade_ulcer  # noqa: E402
from src.followup import FollowUpRecord, TrendAnalyzer  # noqa: E402


def main() -> None:
    """运行演示。"""
    print("=" * 60)
    print("足安随访 · 功能演示")
    print("=" * 60)

    # 1. Wagner 分级辅助
    print("\n[1] Wagner 分级辅助")
    features = UlcerFeatures(
        has_ulcer=True,
        depth_mm=6.0,
        has_infection=True,
        has_osteomyelitis=False,
    )
    grade, reason = grade_ulcer(features)
    print(f"  分级结果: {grade.value} 级 - {grade.description()}")
    print(f"  判定依据: {reason}")

    # 2. 愈合趋势分析（模拟 6 次随访，创面逐步缩小）
    print("\n[2] 愈合趋势分析")
    base = date(2026, 1, 1)
    areas = [12.0, 10.5, 8.8, 7.0, 5.2, 3.6]
    records = [
        FollowUpRecord(
            visit_date=base + timedelta(days=14 * i),
            wound_area_cm2=area,
            wagner_grade=2,
        )
        for i, area in enumerate(areas)
    ]
    trend = TrendAnalyzer().analyze(records)
    print(f"  记录数: {trend.record_count}")
    print(f"  {trend.summary()}")

    print("\n演示完成。提示：安装依赖并放入模型权重后可启用真实 YOLO 检测。")


if __name__ == "__main__":
    main()
