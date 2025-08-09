from typing import Any, Optional


class WebExecutor:
    def __init__(self, browser: str = "chromium", headless: bool = True):
        self.browser = browser
        self.headless = headless

    def run_steps(self, steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
        try:
            from playwright.sync_api import sync_playwright
        except Exception as exc:
            raise RuntimeError("Playwright is not installed. Run 'playwright install' to enable web testing.") from exc

        results: list[dict[str, Any]] = []
        with sync_playwright() as p:
            browser_launcher = getattr(p, self.browser)
            browser = browser_launcher.launch(headless=self.headless)
            context = browser.new_context()
            page = context.new_page()
            try:
                for step in steps:
                    action = step.get("action")
                    if action == "goto":
                        page.goto(step["url"])
                        results.append({"action": action, "ok": True})
                    elif action == "click":
                        page.click(step["selector"]) 
                        results.append({"action": action, "ok": True})
                    elif action == "fill":
                        page.fill(step["selector"], step.get("value", ""))
                        results.append({"action": action, "ok": True})
                    elif action == "assert_text":
                        selector = step["selector"]
                        expected = step["text"]
                        actual = page.locator(selector).inner_text()
                        ok = expected in actual
                        results.append({"action": action, "ok": ok, "actual": actual})
                        if not ok:
                            raise AssertionError(f"Text not found: {expected}")
                    else:
                        results.append({"action": action, "ok": False, "error": f"Unknown action {action}"})
                return results
            finally:
                context.close()
                browser.close()