import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import logging
import os

LOG_DIR = os.path.join(os.getcwd(), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "test_log.txt")

logging.basicConfig(
    filename=LOG_FILE,
    filemode='w',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

SCREENSHOT_DIR = os.path.join(os.getcwd(), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

def pytest_addoption(parser):
    parser.addoption("--language", action='store', default='en', help="Choose language")

@pytest.fixture(scope="function")
def browser(request):
    user_language = request.config.getoption("language")
    options = Options()
    options.add_experimental_option('prefs', {'intl.accept_languages': user_language})
    driver = webdriver.Chrome(options=options)
    driver.set_window_size(1920, 1080)  
    yield driver
    driver.quit()

def pytest_runtest_setup(item):
    logging.info(f"STARTING TEST: {item.name}")

def pytest_runtest_teardown(item, nextitem):
    logging.info(f"FINISHED TEST: {item.name}")

def pytest_runtest_logreport(report):
    if report.when == 'call':
        if report.failed:
            logging.error(f"FAILED TEST: {report.nodeid}")
        elif report.passed:
            logging.info(f"PASSED TEST: {report.nodeid}")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        driver = None
        if "browser" in item.funcargs:
            driver = item.funcargs.get("browser")

        if driver:
            screenshot_file = os.path.join(SCREENSHOT_DIR, f"{item.name}.png")
            driver.save_screenshot(screenshot_file)
            logging.info(f"Screenshot saved to {screenshot_file}")
        else:
            logging.warning(f"No browser fixture for test {item.name}, screenshot skipped")
