from typing import Any, Optional


class AppExecutor:
    def __init__(self, server_url: str, desired_caps: dict[str, Any]):
        self.server_url = server_url
        self.desired_caps = desired_caps

    def run_steps(self, steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
        try:
            from appium import webdriver
        except Exception as exc:
            raise RuntimeError("Appium client not installed. Install 'Appium-Python-Client' and ensure Appium server is running.") from exc

        driver = webdriver.Remote(self.server_url, self.desired_caps)
        results: list[dict[str, Any]] = []
        try:
            for step in steps:
                action = step.get("action")
                if action == "tap":
                    locator = step["locator"]
                    element = driver.find_element(locator.get("by"), locator.get("value"))
                    element.click()
                    results.append({"action": action, "ok": True})
                elif action == "send_keys":
                    locator = step["locator"]
                    element = driver.find_element(locator.get("by"), locator.get("value"))
                    element.send_keys(step.get("text", ""))
                    results.append({"action": action, "ok": True})
                elif action == "assert_text":
                    locator = step["locator"]
                    element = driver.find_element(locator.get("by"), locator.get("value"))
                    text = element.text
                    expected = step["text"]
                    ok = expected in text
                    results.append({"action": action, "ok": ok, "actual": text})
                    if not ok:
                        raise AssertionError(f"Text not found: {expected}")
                else:
                    results.append({"action": action, "ok": False, "error": f"Unknown action {action}"})
            return results
        finally:
            driver.quit()