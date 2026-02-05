import requests
import json
from selenium import webdriver
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup

class FetchInfoWebserviceClient:
    def __init__(self):
        pass
    def _get_table_html(self,table):
        headers: list[str]
        rows: list[list[str]]

    def extract_data(self,url):
        t = r"D:\PythonProject\chromedriver.exe"
        max_attempts = 3  # تعداد دفعات تلاش مجدد
        attempt = 0
        with open("../keys.json", "r", encoding="utf-8") as f:
            keys_dict = json.load(f)

        required_keys = keys_dict["صورت_سود_و_زیان"]

        driver = webdriver.Chrome()
        driver.get(url)
        while attempt < max_attempts:
            try:
                wait = WebDriverWait(driver, 120)

                dropdown_element = wait.until(EC.presence_of_element_located(
                    (By.XPATH, "//select")
                ))
                dropdown = Select(dropdown_element)
                dropdown.select_by_visible_text("صورت سود و زیان")

                wait.until(
                    EC.visibility_of_element_located((By.XPATH, "//table | //app-table"))
                )
                tables = driver.find_elements(By.XPATH, "//table | //app-table")
                target_table = None
                for t in tables:
                    html = t.get_attribute('outerHTML')
                    soup = BeautifulSoup(html, "html.parser")

                    table_text = soup.get_text()
                    if all(key in table_text for key in required_keys):
                        target_table = soup
                        break
                if target_table:
                    print("جدول موردنظر پیدا شد:")
                    table_html = self._get_table_html(target_table)
                    print(target_table.prettify())
                else:
                    print("جدول با کلیدهای مشخص پیدا نشد!")

                break
            except TimeoutException:
                attempt += 1
                print(f"خطا: جدول بارگذاری نشد! تلاش مجدد {attempt}/{max_attempts}")
                driver.refresh()  # صفحه را دوباره بارگذاری کن

            driver.quit()
