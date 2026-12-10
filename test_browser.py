from __future__ import annotations

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


BASE_URL = os.environ.get("PREVIEW_URL", "http://127.0.0.1:7100/")
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_test_output"
OUT.mkdir(exist_ok=True)
REPORT = {
    "console_errors": [],
    "page_errors": [],
    "failed_requests": [],
    "http_errors": [],
    "ignored_navigation_aborts": [],
    "checks": {},
}


def record_failed_request(request) -> None:
    item = {"url": request.url, "error": request.failure}
    if request.failure == "net::ERR_ABORTED" and "/gradio_api/queue/data" in request.url:
        REPORT["ignored_navigation_aborts"].append(item)
    else:
        REPORT["failed_requests"].append(item)


def check_viewport(page, name: str, width: int, height: int) -> None:
    page.set_viewport_size({"width": width, "height": height})
    page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
    page.get_by_text("未检出伪造", exact=True).first.wait_for(timeout=30000)
    page.wait_for_timeout(900)
    metrics = page.evaluate("""() => ({
      horizontal: document.documentElement.scrollWidth > window.innerWidth,
      vertical: document.documentElement.scrollHeight > window.innerHeight,
      bodyVertical: document.body.scrollHeight > window.innerHeight
    })""")
    REPORT["checks"][f"{name}_no_horizontal_scroll"] = not metrics["horizontal"]
    REPORT["checks"][f"{name}_no_vertical_scroll"] = not metrics["vertical"] and not metrics["bodyVertical"]
    REPORT["checks"][f"{name}_panel_count"] = page.locator(".image-panel").count()
    box = page.locator(".summary-html").first.bounding_box()
    REPORT["checks"][f"{name}_content_bottom"] = round(box["y"] + box["height"], 1) if box else -1
    image_boxes = page.locator(".monitor-image").evaluate_all(
        "els => els.map(e => ({width:e.getBoundingClientRect().width, height:e.getBoundingClientRect().height}))"
    )
    REPORT["checks"][f"{name}_image_boxes"] = image_boxes
    REPORT["checks"][f"{name}_character_count"] = page.locator(".char-image").count()
    REPORT["checks"][f"{name}_character_heights"] = page.locator(".char-image").evaluate_all(
        "els => els.map(e => e.getBoundingClientRect().height)"
    )
    input_box = page.locator(".input-panel").bounding_box()
    binary_box = page.locator(".right-column .process-panel").first.bounding_box()
    REPORT["checks"][f"{name}_reference_layout"] = bool(
        input_box and binary_box
        and input_box["x"] < binary_box["x"]
        and input_box["width"] > binary_box["width"]
        and input_box["height"] > page.locator(".standard-panel").bounding_box()["height"]
    )
    page.screenshot(path=str(OUT / f"{name}.jpg"), full_page=False, type="jpeg", quality=88)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page.on("console", lambda message: REPORT["console_errors"].append(message.text) if message.type == "error" else None)
    page.on("pageerror", lambda error: REPORT["page_errors"].append(str(error)))
    page.on("requestfailed", record_failed_request)
    page.on("response", lambda response: REPORT["http_errors"].append({"url": response.url, "status": response.status}) if response.status >= 400 else None)

    check_viewport(page, "monitor_1440_normal", 1440, 900)
    REPORT["checks"]["initial_verdict"] = True
    REPORT["checks"]["two_complete_samples"] = page.get_by_role("radio").count() == 2
    REPORT["checks"]["adhesive_not_selectable"] = page.get_by_text("胶条加一笔", exact=True).count() == 0
    REPORT["checks"]["viewport_meta"] = page.locator('meta[name="viewport"]').count() == 1
    REPORT["checks"]["verdict_font_px"] = page.locator(".verdict-title").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    REPORT["checks"]["panel_font_px"] = page.locator(".panel-title").first.evaluate("e => parseFloat(getComputedStyle(e).fontSize)")

    page.get_by_text("贴片盖字", exact=True).click()
    page.locator(".plate-result strong").filter(has_text="鲁D·W1□5N").wait_for(timeout=30000)
    page.wait_for_timeout(700)
    REPORT["checks"]["magnetic_verdict"] = page.get_by_text("检出伪造", exact=True).count() > 0
    REPORT["checks"]["magnetic_position"] = page.get_by_text("第 5 位", exact=True).count() > 0
    REPORT["checks"]["magnetic_tamper"] = page.get_by_text("磁贴 / 贴片遮挡", exact=False).count() > 0
    page.screenshot(path=str(OUT / "monitor_1440_magnetic.jpg"), full_page=False, type="jpeg", quality=88)
    REPORT["checks"]["broken_images"] = page.locator("img").evaluate_all(
        "imgs => imgs.filter(img => img.complete && img.naturalWidth === 0).map(img => img.src)"
    )
    REPORT["checks"]["page_weight_bytes"] = page.evaluate(
        "performance.getEntriesByType('resource').reduce((sum, item) => sum + (item.encodedBodySize || 0), 0)"
    )
    REPORT["checks"]["request_count"] = page.evaluate("performance.getEntriesByType('resource').length")

    check_viewport(page, "monitor_1920_normal", 1920, 1080)
    check_viewport(page, "monitor_1366_normal", 1366, 768)
    browser.close()

(OUT / "browser_report.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(REPORT, ensure_ascii=False, indent=2))

for name in ("monitor_1440_normal", "monitor_1920_normal", "monitor_1366_normal"):
    assert REPORT["checks"][f"{name}_no_horizontal_scroll"]
    assert REPORT["checks"][f"{name}_no_vertical_scroll"]
    assert REPORT["checks"][f"{name}_panel_count"] == 4
    assert all(box["width"] > 150 and box["height"] > 65 for box in REPORT["checks"][f"{name}_image_boxes"])
    assert REPORT["checks"][f"{name}_image_boxes"][0]["height"] > 200
    assert REPORT["checks"][f"{name}_character_count"] == 7
    assert all(height > 55 for height in REPORT["checks"][f"{name}_character_heights"])
    assert REPORT["checks"][f"{name}_reference_layout"]
assert REPORT["checks"]["monitor_1440_normal_content_bottom"] <= 900
assert REPORT["checks"]["monitor_1920_normal_content_bottom"] <= 1080
assert REPORT["checks"]["monitor_1366_normal_content_bottom"] <= 768
assert REPORT["checks"]["initial_verdict"]
assert REPORT["checks"]["two_complete_samples"]
assert REPORT["checks"]["adhesive_not_selectable"]
assert REPORT["checks"]["viewport_meta"]
assert REPORT["checks"]["verdict_font_px"] >= 30
assert REPORT["checks"]["panel_font_px"] >= 17
assert REPORT["checks"]["magnetic_verdict"]
assert REPORT["checks"]["magnetic_position"]
assert REPORT["checks"]["magnetic_tamper"]
assert not REPORT["checks"]["broken_images"]
assert not REPORT["console_errors"]
assert not REPORT["page_errors"]
assert not REPORT["failed_requests"]
assert not REPORT["http_errors"]
