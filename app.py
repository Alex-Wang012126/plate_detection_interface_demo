from __future__ import annotations

import argparse

import gradio as gr

from demo_cases import CASES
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
.gradio-container { max-width: none !important; padding: 18px 26px 20px !important; }
.gradio-container .main { height: 100% !important; padding: 0 !important; }
.gradio-container .wrap,
.gradio-container main.contain,
.gradio-container main.contain > .column {
  width: 100% !important; height: 100% !important; min-height: 0 !important;
  align-self: stretch !important; align-items: stretch !important; overflow: hidden !important;
}
.gradio-container main.contain > .column {
  display: flex !important; flex-direction: column !important; gap: 14px !important;
}
.top-bar {
  flex: 0 0 50px !important; height: 50px !important; min-height: 50px !important; gap: 18px !important;
  align-items: center !important; padding: 0 2px 8px !important; margin: 0 !important;
  border-bottom: 1px solid #dbe2e9 !important; background: transparent !important;
}
.top-bar .html-container { padding: 0 !important; }
.top-bar .title-html { flex: 1 1 auto !important; }
.top-bar .mode-html { flex: 0 0 auto !important; }
.app-title { display: flex; align-items: center; gap: 11px; white-space: nowrap; }
.app-title::before {
  content: ""; width: 9px; height: 9px; border-radius: 50%; background: #2d9d78;
  box-shadow: 0 0 0 5px rgba(45, 157, 120, 0.11);
}
.app-title strong { font-size: 26px; line-height: 1; letter-spacing: 1px; color: var(--text); }
.mode-badge {
  display: flex; align-items: center; gap: 9px; padding: 9px 15px; border-radius: 9px;
  background: #e7ecf1; color: var(--accent); font-size: 16px; line-height: 1; font-weight: 700;
}
.mode-badge i { width: 7px; height: 7px; border-radius: 50%; background: #557d9f; }
.workspace {
  flex: 1 1 0 !important; height: auto !important; min-height: 0 !important; gap: 18px !important;
  align-items: stretch !important; overflow: hidden !important;
}
.left-column, .right-column {
  min-width: 0 !important; min-height: 0 !important; height: 100% !important;
  display: flex !important; flex-direction: column !important; gap: 14px !important; overflow: hidden !important;
}
.left-column { flex: 0.82 1 0 !important; }
.right-column { flex: 1.18 1 0 !important; }
.image-panel, .characters-panel {
  min-width: 0 !important; min-height: 0 !important;
  display: flex !important; flex-direction: column !important; gap: 7px !important;
  padding: 11px 14px 13px !important; margin: 0 !important; overflow: hidden !important;
  border: 1px solid var(--line) !important; border-radius: 12px !important; background: var(--panel) !important;
  box-shadow: 0 2px 9px rgba(26, 43, 65, 0.035) !important;
}
.capture-panel { flex: 1 1 0 !important; }
.standard-panel { flex: 1.12 1 0 !important; }
.characters-panel { flex: 0.88 1 0 !important; }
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
.standard-panel .monitor-image { border-color: transparent !important; background: transparent !important; }
.standard-panel .monitor-image img {
  width: 72% !important; height: auto !important; max-height: 100% !important;
  aspect-ratio: 22 / 7; object-fit: contain !important;
}
.characters-panel .html-container { padding: 0 !important; }
.char-grid {
  flex: 1 1 0 !important; min-height: 0 !important; height: auto !important;
  gap: 12px !important; justify-content: center !important; align-items: center !important;
  padding: 1px 4px 3px !important;
}
.char-cell {
  flex: 0 1 56px !important; width: 56px !important; min-width: 0 !important; min-height: 0 !important;
  height: clamp(64px, 10vh, 96px) !important; align-self: center !important;
  display: flex !important; flex-direction: column !important; padding: 3px !important;
  border: 1px solid #e7ecf1 !important; border-radius: 8px !important; background: var(--image-bg) !important;
}
.char-image { flex: 1 1 0 !important; min-height: 0 !important; height: auto !important; overflow: hidden !important; }
.char-image > div, .char-image .image-container, .char-image .image-frame { height: 100% !important; min-height: 0 !important; }
.char-image div:has(> img) { height: 100% !important; display: flex !important; align-items: center !important; justify-content: center !important; }
.char-image img { width: 100% !important; height: 100% !important; object-fit: contain !important; background: var(--image-bg) !important; }
.summary-html, .summary-html > div, .summary-html .html-container { padding: 0 !important; margin: 0 !important; height: 100% !important; }
.summary-html { flex: 0 0 102px !important; height: 102px !important; min-height: 102px !important; }
.verdict-banner {
  position: relative; height: 100%; display: grid; grid-template-columns: 0.82fr 0.59fr 0.59fr;
  align-items: stretch; margin: 0; border: 1px solid var(--line); border-radius: 12px;
  background: var(--panel); box-shadow: 0 2px 9px rgba(26, 43, 65, 0.035); overflow: hidden;
}
.verdict-banner::before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: var(--safe);
}
.verdict-banner.danger::before { background: var(--danger); }
.verdict-cell, .plate-result { min-width: 0; display: flex; flex-direction: column; justify-content: center; padding: 10px 22px; }
.plate-result { padding-left: 27px; border-right: 1px solid var(--line); }
.verdict-main { border-right: 1px solid var(--line); }
.verdict-cell > span, .plate-result > span {
  display: block; color: var(--muted); font-size: 15px; line-height: 1.1; margin-bottom: 7px;
}
.verdict-title { color: var(--safe); font-size: 38px; line-height: 1; font-weight: 760; white-space: nowrap; }
.danger .verdict-title { color: var(--danger); }
.verdict-subtitle {
  display: flex; flex-wrap: wrap; align-items: baseline; gap: 3px 7px;
  color: var(--text); font-size: 23px; line-height: 1.2; font-weight: 650;
}
.verdict-position { color: var(--danger); font-size: 18px; white-space: nowrap; }
.plate-result strong {
  color: var(--text); font-family: "Cascadia Mono", "Microsoft YaHei", monospace;
  font-size: 40px; line-height: 1.05; letter-spacing: 2px;
}
footer { display: none !important; }
@media (max-height: 800px) {
  .gradio-container { padding: 14px 22px 16px !important; }
  .top-bar { flex-basis: 45px !important; height: 45px !important; min-height: 45px !important; padding-bottom: 6px !important; }
  .workspace { gap: 16px !important; }
  .left-column, .right-column { gap: 12px !important; }
  .image-panel, .characters-panel { padding: 8px 11px 10px !important; gap: 5px !important; }
  .panel-title { font-size: 18px; line-height: 23px; }
  .standard-panel .monitor-image img { width: 64% !important; }
  .char-cell { height: clamp(60px, 9vh, 72px) !important; }
  .summary-html { flex-basis: 92px !important; height: 92px !important; min-height: 92px !important; }
  .verdict-cell > span, .plate-result > span { font-size: 14px; }
  .verdict-title { font-size: 36px; }
  .verdict-subtitle { font-size: 22px; }
  .plate-result strong { font-size: 38px; }
}

/* 页头保持单行；两张标准化牌面使用一致的显式高度。 */
.top-bar { flex-wrap: nowrap !important; }
.top-bar .header-html { width: 100% !important; flex: 1 1 auto !important; }
.top-content { width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 18px; }
.standard-panel .monitor-image img {
  width: clamp(176px, 28.3vh, 302px) !important; height: clamp(56px, 9vh, 96px) !important;
  max-width: none !important; max-height: none !important; aspect-ratio: 22 / 7;
}
@media (max-height: 800px) {
  .standard-panel .monitor-image img { width: 176px !important; height: 56px !important; }
}

/* 第三页：上方双输入与判决，下方标准化与逐字符结果。 */
.workspace { flex-direction: column !important; gap: 14px !important; }
.top-work, .bottom-work, .inputs-row {
  min-width: 0 !important; min-height: 0 !important; display: flex !important;
  align-items: stretch !important; overflow: hidden !important;
}
.top-work { flex: 1.04 1 0 !important; gap: 14px !important; }
.bottom-work { flex: 1 1 0 !important; gap: 14px !important; }
.inputs-row { flex: 1.9 1 0 !important; gap: 14px !important; }
.top-work .summary-html {
  flex: 1 1 0 !important; height: 100% !important; min-height: 0 !important;
}
.standard-column, .characters-column {
  min-width: 0 !important; min-height: 0 !important; height: 100% !important;
  display: flex !important; flex-direction: column !important; gap: 14px !important; overflow: hidden !important;
}
.standard-column { flex: 0.88 1 0 !important; }
.characters-column { flex: 1.12 1 0 !important; }
.top-work .verdict-banner { display: flex; flex-direction: column; height: 100%; }
.top-work .plate-result {
  flex: 1.05 1 0; border-right: 0; border-bottom: 1px solid var(--line); padding: 12px 24px;
}
.top-work .verdict-cell { flex: 1 1 0; padding: 12px 24px; }
.top-work .verdict-main { border-right: 0; border-bottom: 1px solid var(--line); }
.top-work .verdict-title { font-size: 36px; }
.top-work .verdict-subtitle { font-size: 22px; }
.top-work .plate-result strong { font-size: 38px; }
.standard-panel .monitor-image img {
  width: clamp(176px, 31.5vh, 352px) !important; height: clamp(56px, 10vh, 112px) !important;
}
@media (max-height: 800px) {
  .workspace, .top-work, .bottom-work, .inputs-row, .standard-column, .characters-column { gap: 12px !important; }
  .top-work .plate-result, .top-work .verdict-cell { padding: 9px 18px; }
  .top-work .verdict-title { font-size: 34px; }
  .top-work .verdict-subtitle { font-size: 20px; }
  .top-work .plate-result strong { font-size: 36px; }
  .standard-panel .monitor-image img { width: 176px !important; height: 56px !important; }
}

/* 放大处理结果，并集中对齐文字。 */
.panel-heading { text-align: center !important; }
.top-work .plate-result, .top-work .verdict-cell { align-items: center; text-align: center; }
.top-work .verdict-subtitle { justify-content: center; }
.standard-panel .monitor-image img {
  width: clamp(226px, 37.7vh, 415px) !important; height: clamp(72px, 12vh, 132px) !important;
}
.char-cell {
  flex: 0 1 clamp(62px, 4.8vw, 78px) !important; width: clamp(62px, 4.8vw, 78px) !important;
  height: clamp(84px, 13vh, 140px) !important;
}
@media (max-height: 800px) {
  .standard-panel .monitor-image img { width: 226px !important; height: 72px !important; }
  .char-cell { height: 84px !important; }
}
"""


def result_values(visible: AnalysisResult, infrared: AnalysisResult) -> tuple:
    visible_characters = [path for path, _ in visible.gallery]
    infrared_characters = [path for path, _ in infrared.gallery]
    return (
        infrared.summary,
        visible.original,
        infrared.original,
        visible.standardized,
        infrared.standardized,
        *visible_characters,
        *infrared_characters,
    )


def run_display() -> tuple:
    """双通道占位展示：图片来自两组归档，最终结果统一采用红外通道。"""
    visible = analyze(CASES["normal"].label)
    infrared = analyze(CASES["magnetic"].label)
    return result_values(visible, infrared)


THEME = gr.themes.Base(primary_hue="blue", neutral_hue="slate", radius_size="sm")


def image_panel(title: str, subtitle: str = ""):
    return gr.HTML(
        f'<div class="panel-title">{title}{f"<span>{subtitle}</span>" if subtitle else ""}</div>',
        elem_classes=["panel-heading"],
    )


def character_row():
    images = []
    with gr.Row(elem_classes=["char-grid"], equal_height=True):
        for _ in range(7):
            with gr.Column(elem_classes=["char-cell"]):
                images.append(
                    gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["char-image"])
                )
    return images


def build_app() -> gr.Blocks:
    with gr.Blocks(title=TITLE, fill_width=True) as demo:
        with gr.Row(elem_classes=["top-bar"]):
            gr.HTML(
                f'<div class="top-content"><div class="app-title"><strong>{TITLE}</strong></div>'
                '<div class="mode-badge"><i></i>可见光 + 红外</div></div>',
                elem_classes=["header-html"],
            )

        with gr.Row(elem_classes=["workspace"], equal_height=True):
            with gr.Row(elem_classes=["top-work"], equal_height=True):
                with gr.Row(elem_classes=["inputs-row"], equal_height=True):
                    with gr.Column(elem_classes=["image-panel", "capture-panel", "visible-input"]):
                        image_panel("可见光输入", "彩色 · 车牌定位")
                        visible_original = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                    with gr.Column(elem_classes=["image-panel", "capture-panel", "infrared-input"]):
                        image_panel("红外输入", "850 nm · 车牌定位")
                        infrared_original = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                summary = gr.HTML(elem_classes=["summary-html"])

            with gr.Row(elem_classes=["bottom-work"], equal_height=True):
                with gr.Column(elem_classes=["standard-column"]):
                    with gr.Column(elem_classes=["image-panel", "standard-panel", "visible-standard"]):
                        image_panel("标准化牌面", "可见光")
                        visible_standardized = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                    with gr.Column(elem_classes=["image-panel", "standard-panel", "infrared-standard"]):
                        image_panel("标准化牌面", "红外")
                        infrared_standardized = gr.Image(type="filepath", show_label=False, container=False, buttons=[], interactive=False, elem_classes=["monitor-image"])
                with gr.Column(elem_classes=["characters-column"]):
                    with gr.Column(elem_classes=["characters-panel", "visible-characters"]):
                        image_panel("逐字符结果", "可见光")
                        visible_char_images = character_row()
                    with gr.Column(elem_classes=["characters-panel", "infrared-characters"]):
                        image_panel("逐字符结果", "红外")
                        infrared_char_images = character_row()

        outputs = [
            summary,
            visible_original,
            infrared_original,
            visible_standardized,
            infrared_standardized,
            *visible_char_images,
            *infrared_char_images,
        ]
        demo.load(run_display, outputs=outputs)
    return demo


demo = build_app()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="启动车牌识别与防伪双通道展示界面")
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
