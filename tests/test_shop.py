
import os
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException

URL = "https://www.saucedemo.com/"


@pytest.fixture
def driver(request):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False
    })

    if os.getenv("HEADLESS") == "1":
        options.add_argument("--headless=new")

    browser = webdriver.Chrome(options=options)

    try:
        browser.get(URL)
        yield browser
        Path("reports/screenshots").mkdir(
            parents=True, exist_ok=True
        )
        browser.save_screenshot(
            f"reports/screenshots/{request.node.name}.png"
        )
    finally:
        browser.quit()


def wait(d):
    return WebDriverWait(
        d, 30,
        ignored_exceptions=(StaleElementReferenceException,)
    )


def el(d, key):
    return wait(d).until(
        EC.visibility_of_element_located((By.ID, key))
    )


def click(d, key):
    wait(d).until(
        EC.element_to_be_clickable((By.ID, key))
    ).click()


def login(d, user="standard_user", password="secret_sauce"):
    el(d, "user-name").send_keys(user)
    el(d, "password").send_keys(password)
    click(d, "login-button")

    if user == "standard_user" and password == "secret_sauce":
        wait(d).until(EC.url_contains("inventory.html"))
        wait(d).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, "inventory_list")
            )
        )


def error(d):
    return wait(d).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-test="error"]')
        )
    ).text


def add(d):
    login(d)
    click(d, "add-to-cart-sauce-labs-backpack")
    wait(d).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "shopping_cart_badge"), "1"
        )
    )


def cart(d):
    wait(d).until(
        EC.element_to_be_clickable(
            (By.CLASS_NAME, "shopping_cart_link")
        )
    ).click()
    wait(d).until(EC.url_contains("cart.html"))


def test_01_valid_login(driver):
    login(driver)
    assert "inventory.html" in driver.current_url


def test_02_wrong_password(driver):
    login(driver, password="wrong")
    assert "Username and password do not match" in error(driver)


def test_03_empty_username(driver):
    login(driver, user="")
    assert "Username is required" in error(driver)


def test_04_empty_password(driver):
    login(driver, password="")
    assert "Password is required" in error(driver)


def test_05_locked_user(driver):
    login(driver, user="locked_out_user")
    assert "locked out" in error(driver)


def test_06_add_cart(driver):
    add(driver)
    cart(driver)
    assert wait(driver).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "inventory_item_name"),
            "Sauce Labs Backpack"
        )
    )


def test_07_remove_cart(driver):
    add(driver)
    cart(driver)
    click(driver, "remove-sauce-labs-backpack")
    assert wait(driver).until(
        lambda d: not d.find_elements(
            By.CLASS_NAME, "cart_item"
        )
    )


def test_08_sort_price(driver):
    login(driver)

    sort_box = wait(driver).until(
        EC.element_to_be_clickable(
            (By.CLASS_NAME, "product_sort_container")
        )
    )
    Select(sort_box).select_by_value("lohi")

    def prices_sorted(d):
        elements = d.find_elements(
            By.CLASS_NAME, "inventory_item_price"
        )
        prices = [
            float(e.text.replace("$", ""))
            for e in elements
        ]
        return len(prices) > 1 and prices == sorted(prices)

    assert wait(driver).until(prices_sorted)


def test_09_checkout(driver):
    add(driver)
    cart(driver)
    click(driver, "checkout")
    el(driver, "first-name").send_keys("Test")
    el(driver, "last-name").send_keys("User")
    el(driver, "postal-code").send_keys("100000")
    click(driver, "continue")
    click(driver, "finish")

    assert wait(driver).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "complete-header"),
            "Thank you for your order"
        )
    )


def test_10_logout(driver):
    login(driver)
    click(driver, "react-burger-menu-btn")
    click(driver, "logout_sidebar_link")
    assert el(driver, "login-button").is_displayed()
