import pytest
import os
import time
from selenium import webdriver

self_heal = True # Mark this False to deactivate the self-healing throughout the system

# Fixture to launch and quit browser
@pytest.fixture
def driver1():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # options.add_argument("--headless")  # uncomment for headless runs
    driver = webdriver.Chrome(options=options)
    yield driver
    time.sleep(3894)
    driver.quit()


# Hook to capture screenshot on failure
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        driver = item.funcargs.get("driver1", None)
        if driver:
            screenshot_dir = os.path.join(os.getcwd(), "screenshots")
            os.makedirs(screenshot_dir, exist_ok=True)

            timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
            screenshot_path = os.path.join(
                screenshot_dir, f"{item.name}_{timestamp}.png"
            )

            driver.save_screenshot(screenshot_path)

            # ✅ Attach screenshot in pytest-html report
            if item.config.pluginmanager.hasplugin("html"):
                extra = getattr(rep, "extra", [])
                import pytest_html
                extra.append(pytest_html.extras.png(screenshot_path))
                extra.append(pytest_html.extras.text(f"Saved: {screenshot_path}"))
                rep.extra = extra


# ✅ Hook to set HTML report filename dynamically
def pytest_configure(config):
    if config.pluginmanager.hasplugin("html"):
        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        report_path = os.path.join(reports_dir, f"report_{timestamp}.html")

        config.option.htmlpath = report_path
        config.option.self_contained_html = True
