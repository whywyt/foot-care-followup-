"""愈合趋势分析单元测试。"""

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.followup import (
    FollowUpRecord,
    TrendAnalyzer,
    TrendDirection,
)


def _make_records(areas: list[float]) -> list[FollowUpRecord]:
    base = date(2026, 1, 1)
    return [
        FollowUpRecord(
            visit_date=base + timedelta(days=14 * i),
            wound_area_cm2=area,
            wagner_grade=2,
        )
        for i, area in enumerate(areas)
    ]


def test_improving_trend() -> None:
    result = TrendAnalyzer().analyze(_make_records([12.0, 10.0, 8.0, 6.0]))
    assert result.direction == TrendDirection.IMPROVING
    assert result.slope_per_day < 0


def test_worsening_trend() -> None:
    result = TrendAnalyzer().analyze(_make_records([5.0, 6.0, 7.0, 9.0]))
    assert result.direction == TrendDirection.WORSENING
    assert result.slope_per_day > 0


def test_stable_trend() -> None:
    result = TrendAnalyzer().analyze(_make_records([10.0, 10.2, 9.9, 10.1]))
    assert result.direction == TrendDirection.STABLE


def test_insufficient_records() -> None:
    result = TrendAnalyzer().analyze(_make_records([10.0, 9.0]))
    assert result.direction == TrendDirection.INSUFFICIENT


def test_record_roundtrip() -> None:
    record = FollowUpRecord(
        visit_date=date(2026, 3, 1),
        wound_area_cm2=5.5,
        wagner_grade=2,
    )
    restored = FollowUpRecord.from_dict(record.to_dict())
    assert restored == record
