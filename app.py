from __future__ import annotations

import argparse

import gradio as gr

from demo_cases import CASES, DEFAULT_CASE_LABEL
from pipeline import AnalysisResult, analyze


TITLE = "车牌识别与防伪"

CSS = """
:root {
  --bg: #f3f5f8;
  --panel: #ffffff;
  --image-bg: #f7f9fb;
  --line: #e1e7ed;
  --text: #17243a;
  --muted: #748196;
  --accent: #244d78;
  --safe: #16855b;
  --danger: #cf4545;
}
* { box-sizing: border-box; }
html, body, gradio-app, .gradio-container {
  width: 100% !important; height: 100% !important; margin: 0 !important; overflow: hidden !important;
}
body, .gradio-container {
  background: var(--bg) !important; color: var(--text);
  font-family: "Aptos", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
}
.gradio-container { max-width: none !important; padding: 12px 18px 16px !important; }
.gradio-container .main { height: 100% !important; padding: 0 !important; }
.gradio-container .wrap,
.gradio-container main.contain,
.gradio-container main.contain > .column {
  width: 100% !important; height: 100% !important; min-height: 0 !important;
  align-self: stretch !important; align-items: stretch !important; overflow: hidden !important;
}
.gradio-container main.contain > .column {
  display: flex !important; flex-direction: column !important; gap: 12px !important;
}
.top-bar {
  flex: 0 0 50px !important; height: 50px !important; min-height: 50px !important; gap: 18px !important;
  align-items: center !important; padding: 0 2px 8px !important; margin: 0 !important;
  border-bottom: 1px solid #dbe2e9 !important; background: transparent !important;
}
.top-bar .html-container { flex: 1 1 auto !important; padding: 0 !important; }
.app-title { display: flex; align-items: center; gap: 11px; white-space: nowrap; }
.app-title::before {
  content: ""; width: 9px; height: 9px; border-radius: 50%; background: #2d9d78;
  box-shadow: 0 0 0 5px rgba(45, 157, 120, 0.11);
}
.app-title strong { font-size: 26px; line-height: 1; letter-spacing: 1px; color: var(--text); }
.sample-switch { min-width: 340px !important; flex: 0 0 340px !important; }
.sample-switch > div, .sample-switch fieldset { height: 100% !important; margin: 0 !important; }
.sample-switch .wrap { display: flex !important; flex-direction: row !important; justify-content: flex-end !important; gap: 8px !important; }
.sample-switch label {
  min-height: 38px !important; padding: 7px 16px !important; margin: 0 !important;
  border: 1px solid transparent !important; border-radius: 9px !important; background: #e7ecf1 !important;
  color: #526177 !important; font-size: 17px !important; font-weight: 650 !important;
}
.sample-switch label:has(input:checked) { background: var(--accent) !important; color: #ffffff !important; }
.sample-switch label:has(input:checked) span { color: #ffffff !important; }
.sample-switch span { color: #526177 !important; font-size: 17px !important; }
.sample-switch input { accent-color: var(--accent); }
.workspace {
  flex: 1 1 0 !important; height: auto !important; min-height: 0 !important; gap: 14px !important;
  align-items: stretch !important; overflow: hidden !important;
}
.left-column, .right-column {
  min-width: 0 !important; min-height: 0 !important; height: 100% !important;
  display: flex !important; flex-direction: column !important; gap: 12px !important; overflow: hidden !important;
}
.left-column { flex: 1.12 1 0 !important; }
.right-column { flex: 1 1 0 !important; }
.image-panel, .characters-panel {
  min-width: 0 !important; min-height: 0 !important;
  display: flex !important; flex-direction: column !important; gap: 8px !important;
  padding: 11px 13px 13px !important; margin: 0 !important; overflow: hidden !important;
  border: 1px solid var(--line) !important; border-radius: 12px !important; background: var(--panel) !important;
  box-shadow: 0 2px 9px rgba(26, 43, 65, 0.035) !important;
}
.input-panel { flex: 1 1 0 !important; }
.standard-panel { flex: 0 0 clamp(148px, 21vh, 190px) !important; }
.process-panel { flex: 0.94 1 0 !important; }
.characters-panel { flex: 1.06 1 0 !important; }
.panel-heading, .panel-heading > div, .panel-heading .html-container { padding: 0 !important; margin: 0 !important; }
.panel-heading { flex: 0 0 auto !important; }
.panel-title { color: var(--text); font-size: 19px; line-height: 25px; font-weight: 700; letter-spacing: 0.2px; }
.panel-title span { color: var(--muted); font-size: 13px; font-weight: 400; margin-left: 8px; }
.monitor-image {
  flex: 1 1 0 !important; min-height: 0 !important; height: auto !important; overflow: hidden !important;
  border: 1px solid #edf1f4 !important; border-radius: 8px !important; background: var(--image-bg) !important;
}
.monitor-image > div, .monitor-image .image-container, .monitor-image .image-frame {
  height: 100% !important; min-height: 0 !important; max-height: none !important;
}
.monitor-image div:has(> img) {
  height: 100% !important; max-height: 100% !important; display: flex !important;
  align-items: center !important; justify-content: center !important;
}
.monitor-image img {
  width: 100% !important; height: 100% !important; max-height: 100% !important;
  object-fit: contain !important; background: var(--image-bg) !important;
}
.characters-panel .html-container { padding: 0 !important; }
.char-grid { flex: 1 1 0 !important; min-height: 0 !important; height: auto !important; gap: 8px !important; }
.char-cell {
  flex: 1 1 0 !important; min-width: 0 !important; min-height: 0 !important;
  display: flex !important; flex-direction: column !important; padding: 4px !important;
  border: 1px solid #e7ecf1 !important; border-radius: 8px !important; background: var(--image-bg) !important;
}
.char-image { flex: 1 1 0 !important; min-height: 0 !important; height: auto !important; overflow: hidden !important; }
.char-image > div, .char-image .image-container, .char-image .image-frame { height: 100% !important; min-height: 0 !important; }
.char-image div:has(> img) { height: 100% !important; display: flex !important; align-items: center !important; justify-content: center !important; }
.char-image img { width: 100% !important; height: 100% !important; object-fit: contain !important; background: var(--image-bg) !important; }
.summary-html, .summary-html > div, .summary-html .html-container { padding: 0 !important; margin: 0 !important; height: 100% !important; }
.summary-html { flex: 0 0 88px !important; height: 88px !important; min-height: 88px !important; }
.verdict-banner {
  position: relative; height: 100%; display: grid; grid-template-columns: 1.12fr 0.52fr 0.48fr;
  align-items: stretch; margin: 0; border: 1px solid var(--line); border-radius: 12px;
  background: var(--panel); box-shadow: 0 2px 9px rgba(26, 43, 65, 0.035); overflow: hidden;
}
.verdict-banner::before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: var(--safe);
}
.verdict-banner.danger::before { background: var(--danger); }
.verdict-cell, .plate-result { min-width: 0; display: flex; flex-direction: column; justify-content: center; padding: 9px 22px; }
.plate-result { padding-left: 27px; border-right: 1px solid var(--line); }
.verdict-main { border-right: 1px solid var(--line); }
.verdict-cell > span, .plate-result > span {
  display: block; color: var(--muted); font-size: 13px; line-height: 1.1; margin-bottom: 6px;
}
.verdict-title { color: var(--safe); font-size: 32px; line-height: 1; font-weight: 760; white-space: nowrap; }
.danger .verdict-title { color: var(--danger); }
.verdict-subtitle { color: var(--text); font-size: 21px; line-height: 1.2; font-weight: 650; white-space: nowrap; }
.verdict-position { color: var(--danger); margin-left: 8px; font-size: 17px; }
.plate-result strong {
  color: var(--text); font-family: "Cascadia Mono", "Microsoft YaHei", monospace;
  font-size: 33px; line-height: 1.05; letter-spacing: 2px;
}
footer { display: none !important; }
input:focus-visible, button:focus-visible, label:has(input:focus-visible) { outline: 3px solid #79a7cf !important; outline-offset: 2px !important; }
@media (max-height: 800px) {
  .gradio-container { padding-top: 9px !important; padding-bottom: 11px !important; }
  .gradio-container main.contain > .column { gap: 9px !important; }
  .top-bar { flex-basis: 45px !important; height: 45px !important; min-height: 45px !important; padding-bottom: 6px !important; }
  .workspace, .left-column, .right-column { gap: 9px !important; }
  .image-panel, .characters-panel { padding: 8px 11px 10px !important; gap: 5px !important; }
  .standard-panel { flex-basis: 145px !important; }
  .panel-title { font-size: 18px; line-height: 23px; }
  .summary-html { flex-basis: 80px !important; height: 80px !important; min-height: 80px !important; }
  .verdict-title { font-size: 30px; }
  .plate-result strong { font-size: 30px; }
}
@media (max-width: 1200px) {
  .app-title strong { font-size: 23px; }
  .sample-switch { min-width: 310px !important; flex-basis: 310px !important; }
  .verdict-subtitle { font-size: 18px; }
  .verdict-position { display: block; margin: 3px 0 0; }
}

/* 更宽松的页面留白，以及统一、克制的图片展示尺寸。 */
.gradio-container { padding: 18px 26px 20px !important; }
.gradio-container main.contain > .column { gap: 14px !important; }
.workspace { gap: 18px !important; }
.left-column, .right-column { gap: 14px !important; }
.image-panel, .characters-panel { padding: 12px 15px 14px !important; }
.process-panel .monitor-image { border-color: transparent !important; background: transparent !important; }
.process-panel .monitor-image img {
  width: 68% !important; height: auto !important; max-height: 100% !important;
  aspect-ratio: 22 / 7; object-fit: contain !important;
}
.char-grid {
  gap: 12px !important; justify-content: center !important; align-items: center !important;
  padding: 2px 4px 5px !important;
}
.char-cell {
  flex: 0 1 68px !important; width: 68px !important;
  height: clamp(104px, 15vh, 152px) !important; min-height: 0 !important;
  align-self: center !important; padding: 3px !important;
}
.summary-html { flex-basis: 102px !important; height: 102px !important; min-height: 102px !important; }
.verdict-cell, .plate-result { padding: 10px 22px; }
.verdict-cell > span, .plate-result > span { font-size: 15px; margin-bottom: 7px; }
.verdict-title { font-size: 38px; }
.verdict-subtitle {
  display: flex; flex-wrap: wrap; align-items: baseline; gap: 3px 7px;
  font-size: 23px; white-space: normal;
}
.verdict-position { margin-left: 0; font-size: 18px; white-space: nowrap; }
.plate-result strong { font-size: 40px; }
@media (max-height: 800px) {
  .gradio-container { padding: 14px 22px 16px !important; }
  .workspace { gap: 16px !important; }
  .left-column, .right-column { gap: 12px !important; }
  .process-panel .monitor-image img { width: 64% !important; }
  .char-cell { height: clamp(100px, 15vh, 120px) !important; }
  .summary-html { flex-basis: 92px !important; height: 92px !important; min-height: 92px !important; }
  .verdict-cell > span, .plate-result > span { font-size: 14px; }
  .verdict-title { font-size: 36px; }
  .verdict-subtitle { font-size: 22px; }
  .plate-result strong { font-size: 38px; }
}
"""


def result_values(result: AnalysisResult) -> tuple:
    character_images = [path for path, _ in result.gallery]
    return (
        result.summary,
        result.original,
        result.standardized,
        result.binary,
        result.segmentation,
        *character_images,
    )


def run_display(sample_label: str) -> tuple:
    return result_values(analyze(sample_label))


THEME = gr.themes.Base(primary_hue="blue", neutral_hue="slate", radius_size="sm")


def image_panel(title: str, subtitle: str = ""):
    return gr.HTML(
        f'<div class="panel-title">{title}{f"<span>{subtitle}</span>" if subtitle else ""}</div>',
        elem_classes=["panel-heading"],
    )


def build_app() -> gr.Blocks:
    with gr.Blocks(title=TITLE, fill_width=True) as demo:
        with gr.Row(elem_classes=["top-bar"]):
            gr.HTML(f'<div class="app-title"><strong>{TITLE}</strong></div>')
            sample_label = gr.Radio(
                choices=[("正常蓝牌", CASES["normal"].label), ("贴片盖字", CASES["magnetic"].label)],
                value=DEFAULT_CASE_LABEL,
                show_label=False,
                container=False,
                interactive=True,
                elem_classes=["sample-switch"],
            )

        with gr.Row(elem_classes=["workspace"], equal_height=True):
            with gr.Column(elem_classes=["left-column"]):
                with gr.Column(elem_classes=["image-panel", "input-panel"]):
                    image_panel("原始输入", "车牌定位")
                    original = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                with gr.Column(elem_classes=["image-panel", "standard-panel"]):
                    image_panel("标准化牌面")
                    standardized = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])

            with gr.Column(elem_classes=["right-column"]):
                with gr.Column(elem_classes=["image-panel", "process-panel"]):
                    image_panel("字形图", "黑白掩模")
                    binary = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                with gr.Column(elem_classes=["image-panel", "process-panel"]):
                    image_panel("字符分割")
                    segmentation = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                with gr.Column(elem_classes=["characters-panel"]):
                    image_panel("逐字符结果")
                    with gr.Row(elem_classes=["char-grid"], equal_height=True):
                        char_images = []
                        for _ in range(7):
                            with gr.Column(elem_classes=["char-cell"]):
                                char_images.append(
                                    gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["char-image"])
                                )

        summary = gr.HTML(elem_classes=["summary-html"])

        outputs = [summary, original, standardized, binary, segmentation, *char_images]
        sample_label.change(run_display, inputs=sample_label, outputs=outputs, api_name="display_case")
        demo.load(run_display, inputs=sample_label, outputs=outputs)
    return demo


demo = build_app()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="启动车牌识别与防伪监控展示界面")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址，默认 127.0.0.1")
    parser.add_argument("--port", type=int, default=7100, help="监听端口，默认 7100")
    parser.add_argument("--share", action="store_true", help="创建 Gradio 公网分享链接（默认关闭）")
    args = parser.parse_args()
    demo.queue(default_concurrency_limit=1).launch(
        server_name=args.host,
        server_port=args.port,
        share=args.share,
        inbrowser=False,
        show_error=True,
        theme=THEME,
        css=CSS,
    )
