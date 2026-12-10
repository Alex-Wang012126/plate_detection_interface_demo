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
    page.get_by_text("检出伪造", exact=True).first.wait_for(timeout=30000)
    page.locator(".infrared-characters img").first.wait_for(timeout=30000)
    page.wait_for_timeout(900)
    metrics = page.evaluate("""() => ({
      horizontal: document.documentElement.scrollWidth > window.innerWidth,
      vertical: document.documentElement.scrollHeight > window.innerHeight,
      bodyVertical: document.body.scrollHeight > window.innerHeight
    })""")
    REPORT["checks"][f"{name}_no_horizontal_scroll"] = not metrics["horizontal"]
    REPORT["checks"][f"{name}_no_vertical_scroll"] = not metrics["vertical"] and not metrics["bodyVertical"]
    REPORT["checks"][f"{name}_capture_count"] = page.locator(".capture-panel").count()
    REPORT["checks"][f"{name}_standard_count"] = page.locator(".standard-panel").count()
    REPORT["checks"][f"{name}_character_panels"] = page.locator(".characters-panel").count()
    REPORT["checks"][f"{name}_character_count"] = page.locator(".char-image").count()
    box = page.locator(".bottom-work").bounding_box()
    REPORT["checks"][f"{name}_content_bottom"] = round(box["y"] + box["height"], 1) if box else -1
    image_boxes = page.locator(".monitor-image").evaluate_all(
        "els => els.map(e => ({width:e.getBoundingClientRect().width, height:e.getBoundingClientRect().height}))"
    )
    REPORT["checks"][f"{name}_image_boxes"] = image_boxes
    REPORT["checks"][f"{name}_character_heights"] = page.locator(".char-image").evaluate_all(
        "els => els.map(e => e.getBoundingClientRect().height)"
    )
    standard_images = page.locator(".standard-panel .monitor-image img").evaluate_all(
        "imgs => imgs.map(img => ({width:img.getBoundingClientRect().width, height:img.getBoundingClientRect().height}))"
    )
    REPORT["checks"][f"{name}_standard_images"] = standard_images
    visible_input = page.locator(".visible-input").bounding_box()
    infrared_input = page.locator(".infrared-input").bounding_box()
    summary = page.locator(".top-work .summary-html").first.bounding_box()
    visible_standard = page.locator(".visible-standard").bounding_box()
    infrared_standard = page.locator(".infrared-standard").bounding_box()
    visible_characters = page.locator(".visible-characters").bounding_box()
    infrared_characters = page.locator(".infrared-characters").bounding_box()
    REPORT["checks"][f"{name}_reference_layout"] = all(
        (
            visible_input["x"] < infrared_input["x"] < summary["x"],
            abs(visible_input["y"] - infrared_input["y"]) < 2,
            visible_standard["y"] > visible_input["y"] + visible_input["height"] - 2,
            visible_standard["y"] < infrared_standard["y"],
            visible_standard["x"] < visible_characters["x"],
            visible_characters["y"] < infrared_characters["y"],
        )
    )
    page.screenshot(path=str(OUT / f"{name}.jpg"), full_page=False, type="jpeg", quality=88)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page.on("console", lambda message: REPORT["console_errors"].append(message.text) if message.type == "error" else None)
    page.on("pageerror", lambda error: REPORT["page_errors"].append(str(error)))
    page.on("requestfailed", record_failed_request)
    page.on("response", lambda response: REPORT["http_errors"].append({"url": response.url, "status": response.status}) if response.status >= 400 else None)

    check_viewport(page, "dual_1440", 1440, 900)
    REPORT["checks"]["infrared_plate"] = page.locator(".plate-result strong").inner_text() == "鲁D·W1□5N"
    REPORT["checks"]["infrared_verdict"] = page.get_by_text("检出伪造", exact=True).count() > 0
    REPORT["checks"]["infrared_position"] = page.get_by_text("第 5 位", exact=True).count() > 0
    REPORT["checks"]["infrared_tamper"] = page.get_by_text("磁贴 / 贴片遮挡", exact=False).count() > 0
    REPORT["checks"]["no_sample_switch"] = page.get_by_role("radio").count() == 0
    REPORT["checks"]["dual_channel_badge"] = page.get_by_text("可见光 + 红外", exact=True).count() > 0
    REPORT["checks"]["viewport_meta"] = page.locator('meta[name="viewport"]').count() == 1
    REPORT["checks"]["title_width"] = page.locator(".app-title strong").bounding_box()["width"]
    REPORT["checks"]["verdict_font_px"] = page.locator(".verdict-title").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    REPORT["checks"]["panel_font_px"] = page.locator(".panel-title").first.evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    visible_char_src = page.locator(".visible-characters img").first.get_attribute("src") or ""
    infrared_char_src = page.locator(".infrared-characters img").first.get_attribute("src") or ""
    REPORT["checks"]["distinct_channel_assets"] = visible_char_src != infrared_char_src
    REPORT["checks"]["broken_images"] = page.locator("img").evaluate_all(
        "imgs => imgs.filter(img => img.complete && img.naturalWidth === 0).map(img => img.src)"
    )
    REPORT["checks"]["page_weight_bytes"] = page.evaluate(
        "performance.getEntriesByType('resource').reduce((sum, item) => sum + (item.encodedBodySize || 0), 0)"
    )
    REPORT["checks"]["request_count"] = page.evaluate("performance.getEntriesByType('resource').length")

    check_viewport(page, "dual_1920", 1920, 1080)
    check_viewport(page, "dual_1366", 1366, 768)
    browser.close()

(OUT / "browser_report.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(REPORT, ensure_ascii=False, indent=2))

for name in ("dual_1440", "dual_1920", "dual_1366"):
    assert REPORT["checks"][f"{name}_no_horizontal_scroll"]
    assert REPORT["checks"][f"{name}_no_vertical_scroll"]
    assert REPORT["checks"][f"{name}_capture_count"] == 2
    assert REPORT["checks"][f"{name}_standard_count"] == 2
    assert REPORT["checks"][f"{name}_character_panels"] == 2
    assert REPORT["checks"][f"{name}_character_count"] == 14
    assert all(box["width"] > 150 and box["height"] > 50 for box in REPORT["checks"][f"{name}_image_boxes"])
    assert len(set(REPORT["checks"][f"{name}_character_heights"])) == 1
    assert all(height > 50 for height in REPORT["checks"][f"{name}_character_heights"])
    standard_images = REPORT["checks"][f"{name}_standard_images"]
    assert len(standard_images) == 2
    assert abs(standard_images[0]["width"] - standard_images[1]["width"]) < 1
    assert all(abs(image["width"] / image["height"] - 22 / 7) < 0.03 for image in standard_images)
    assert REPORT["checks"][f"{name}_reference_layout"]
assert REPORT["checks"]["dual_1440_content_bottom"] <= 900
assert REPORT["checks"]["dual_1920_content_bottom"] <= 1080
assert REPORT["checks"]["dual_1366_content_bottom"] <= 768
assert REPORT["checks"]["infrared_plate"]
assert REPORT["checks"]["infrared_verdict"]
assert REPORT["checks"]["infrared_position"]
assert REPORT["checks"]["infrared_tamper"]
assert REPORT["checks"]["no_sample_switch"]
assert REPORT["checks"]["dual_channel_badge"]
assert REPORT["checks"]["viewport_meta"]
assert REPORT["checks"]["title_width"] > 150
assert REPORT["checks"]["verdict_font_px"] >= 30
assert REPORT["checks"]["panel_font_px"] >= 17
assert REPORT["checks"]["distinct_channel_assets"]
assert not REPORT["checks"]["broken_images"]
assert not REPORT["console_errors"]
assert not REPORT["page_errors"]
assert not REPORT["failed_requests"]
assert not REPORT["http_errors"]
