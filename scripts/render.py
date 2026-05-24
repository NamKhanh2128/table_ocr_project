import os
from playwright.sync_api import sync_playwright

def html_to_image(html_string, output_path, width=800, height=600):
    temp_html = "temp_render.html"
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_string)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(f"file://{os.path.abspath(temp_html)}")
        page.wait_for_timeout(500)  # Đợi font tải
        page.screenshot(path=output_path, full_page=True)
        browser.close()
    os.remove(temp_html)
