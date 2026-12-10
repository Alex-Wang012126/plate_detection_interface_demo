"""纯展示数据装配：只读取既有图片路径和归档判决，不执行图像处理。"""

from __future__ import annotations

import html
import json
from dataclasses import dataclass
from typing import Any, Optional

from demo_cases import CASE_BY_LABEL, DemoCase


@dataclass
class AnalysisResult:
    summary: str
    original: str
    detection: Optional[str]
    standardized: Optional[str]
    binary: Optional[str]
    segmentation: Optional[str]
    gallery: list[tuple[str, str]]
    sample_rows: list[list[str]]
    char_rows: list[list[str]]
    location_note: str
    normalization_note: str
    segmentation_note: str
    report_json: str

    def as_tuple(self) -> tuple[Any, ...]:
        return tuple(self.__dict__[field] for field in self.__dataclass_fields__)


def note(text: str) -> str:
    return f'<div class="step-note">{html.escape(text)}</div>'


def verdict_html(case: DemoCase) -> str:
    css_class = "danger" if case.is_forged else "safe"
    positions = ""
    if case.positions:
        positions = f' <span class="verdict-position">第 {"、".join(map(str, case.positions))} 位</span>'
    return f"""
    <section class="verdict-banner {css_class}" aria-live="polite">
      <div class="plate-result">
        <span>识别号牌</span>
        <strong>{html.escape(case.plate)}</strong>
      </div>
      <div class="verdict-cell verdict-main">
        <span>最终判决</span>
        <div class="verdict-title">{html.escape(case.verdict)}</div>
      </div>
      <div class="verdict-cell">
        <span>伪造手段</span>
        <div class="verdict-subtitle">{html.escape(case.tamper_type)}{positions}</div>
      </div>
    </section>
    """


def analyze_case(case: DemoCase) -> AnalysisResult:
    """将一份既有结果映射到界面，不生成、修改或补算任何图片。"""
    gallery = [
        (str(path), f"{index} · {char}")
        for index, (path, char) in enumerate(zip(case.char_paths, case.chars), start=1)
    ]
    sample_rows = [
        ["图像通道", case.channel],
        ["号牌颜色", case.color],
        ["号牌类型", case.plate_type],
        ["关注位序", "、".join(map(str, case.positions)) if case.positions else "无"],
        ["结果来源", "项目预先生成的归档文件"],
    ]

    char_rows = []
    for index, char in enumerate(case.chars, start=1):
        if case.key == "magnetic" and index in case.positions:
            status, evidence = "缺失", "字符格内反光字形缺失"
        elif case.key == "adhesive" and index in case.positions:
            status, evidence = "异常", "局部暗区 / 附加笔画"
        else:
            status, evidence = "正常", "未见独立异常证据"
        char_rows.append([str(index), char, status, evidence])

    has_segmentation_assets = case.binary_path is not None or case.segmentation_path is not None or bool(case.char_paths)
    segmentation_text = "直接展示项目提供的字形图、字符分割图和逐字符裁剪；界面不重新分割或识别。"
    if not has_segmentation_assets:
        segmentation_text = "当前归档未提供该样本的独立字形图、分割图和逐字符裁剪，对应区域留空，不进行补算。"

    report = {
        "result_source": "archived_project_result",
        "sample": case.key,
        "plate_number": case.plate,
        "plate_color": case.color,
        "plate_type": case.plate_type,
        "channel": case.channel,
        "is_forged": case.is_forged,
        "verdict": case.verdict,
        "tamper_type": case.tamper_type,
        "positions": list(case.positions),
        "characters": list(case.chars),
        "note": case.evidence_note,
    }
    return AnalysisResult(
        summary=verdict_html(case),
        original=str(case.input_path),
        detection=str(case.detection_path) if case.detection_path else None,
        standardized=str(case.standardized_path) if case.standardized_path else None,
        binary=str(case.binary_path) if case.binary_path else None,
        segmentation=str(case.segmentation_path) if case.segmentation_path else None,
        gallery=gallery,
        sample_rows=sample_rows,
        char_rows=char_rows,
        location_note=note(case.detection_note),
        normalization_note=note("直接显示项目预先生成的牌照标准化映射结果；界面不执行透视变换、缩放或质量计算。"),
        segmentation_note=note(segmentation_text),
        report_json=json.dumps(report, ensure_ascii=False, indent=2),
    )


def analyze(sample_label: str) -> AnalysisResult:
    return analyze_case(CASE_BY_LABEL[sample_label])
