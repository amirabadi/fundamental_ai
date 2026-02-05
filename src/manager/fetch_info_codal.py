import json
import random
from os import listdir
from os.path import isfile, join

from src.utility.normalize_persian_text_utilities import NormalizePersianTextUtilities
from src.utility.number_utilities import NumberUtilities
import pandas as pd
import numpy as np
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait


class FetchInfoCodal:

    def __init__(self):
        self.path_report = 'src/data/parq/report/'

    def fetch_codal_info(self):
        mypath = 'src/data/parq/arrangement/'
        only_file = [f for f in listdir(mypath) if isfile(join(mypath, f))]
        for file in only_file:
            mypath_file = join(mypath, file)
            data = pd.read_parquet(mypath_file)
            self._convert_codal_data_frame(data, file)

    def _group_exists(self,text,keys):
        text =NormalizePersianTextUtilities.normalize_fa(text)
        for key in keys:
            if NormalizePersianTextUtilities.normalize_fa(key) in text:
                return True
        return False

    def _make_columns_unique(self,columns):
        seen = {}
        new_cols = []
        for col in columns:
            if col not in seen:
                seen[col] = 0
                new_cols.append(col)
            else:
                seen[col] += 1
                new_cols.append(f"{col}__{seen[col]}")
        return new_cols

    def _extract_headers_from_th(self,rows):
        max_cols = 0
        max_cols = 0
        header_map = {}
        # اول همه هدرها رو پیدا می‌کنیم
        for row_idx, row in enumerate(rows):
            ths = row.find_all("th")
            col_idx = 0
            for th in ths:
                # پیدا کردن اولین ستون خالی
                while (row_idx, col_idx) in header_map:
                    col_idx += 1

                rowspan = int(th.get("rowspan", 1))
                colspan = int(th.get("colspan", 1))
                text = th.get_text(strip=True)

                # پر کردن خانه‌ها با توجه به rowspan و colspan
                for r in range(rowspan):
                    for c in range(colspan):
                        header_map[(row_idx + r, col_idx + c)] = text
                col_idx += colspan
            max_cols = max(max_cols, col_idx)

            # ساخت هدر نهایی بر اساس ستون‌ها
        headers = []
        for col in range(max_cols):
            # پیدا کردن اولین مقدار غیر None در ستون
            header_texts = []
            for row in range(len(rows)):
                if (row, col) in header_map:
                    header_texts.append(header_map[(row, col)])
            headers.append(" | ".join(header_texts))  # اگر چند سطح داشته باشه با | جدا می‌کنیم
        print("Headers:", headers)
        return headers

    def _is_header_like(self,row):
        texts = [td.get_text(strip=True) for td in row.find_all("td")]
        if not texts:
            return False
        numeric_ratio = sum(t.replace(',', '').isdigit() for t in texts) / len(texts)
        return numeric_ratio < 0.3

    def _get_name_symbol(self,file):
        return file[10:].split('.')[0]

    def _data_read(self,target_table,new_file_name):
        rows = target_table.find_all("tr")
        headers = []
        max_cols = 0

        if target_table.find_all("th"):
            headers = self._extract_headers_from_th(rows)
            max_cols = len(headers)
        else:
            first_row = rows[0]
            tds = first_row.find_all("td")
            if self._is_header_like(first_row):
                headers = [td.get_text(strip=True) for td in tds]
                rows = rows[1:]
            else:
                headers = [f"col_{i}" for i in range(len(tds))]
            max_cols = len(headers)

        # --- استخراج داده‌ها ---
        data = []
        cell_map = {}
        for row_idx, row in enumerate(rows):
            tds = row.find_all("td")
            if not tds:
                continue
            row_data = [""] * max_cols
            col_idx = 0
            td_idx = 0
            while col_idx < max_cols and td_idx < len(tds):
                # اگر خانه توسط rowspan قبلی پر شده، رد کن
                while (row_idx, col_idx) in cell_map:
                    row_data[col_idx] = cell_map[(row_idx, col_idx)]
                    col_idx += 1

                td = tds[td_idx]
                text = td.get_text(strip=True)
                rowspan = int(td.get("rowspan", 1))
                colspan = int(td.get("colspan", 1))

                for r in range(rowspan):
                    for c in range(colspan):
                        target_row = row_idx + r
                        target_col = col_idx + c
                        if target_row == row_idx:
                            row_data[target_col] = text
                        else:
                            cell_map[(target_row, target_col)] = text
                col_idx += colspan
                td_idx += 1
            data.append(row_data)
        # print(pprint(data))
        unique_header = self._make_columns_unique(headers)
        df = pd.DataFrame(data, columns=unique_header)
        mypath = 'src/data/parq/report/'
        df.to_parquet(join(mypath,new_file_name+'.parquet'), engine='pyarrow')

    def _create_driver(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-gpu")
        options.add_argument("--start-maximized")
        return webdriver.Chrome(options=options)

    def valid_title(self, txt):
        txt = NormalizePersianTextUtilities.normalize_fa(txt)
        blacklist = [
            'پیش بینی', 'افشا', 'گزارش', 'مشخصات', 'مدیر', 'انتصابات',
            'آگهی', 'تصمیمات', 'توضیحات', 'پرداخت', 'سرمایه',
            'فروش', 'حق', 'استفاده', 'کنفرانس', 'نوسان',
            'تعلیق', 'فرصت'
        ]
        return not any(NormalizePersianTextUtilities.normalize_fa(b) in txt for b in blacklist)

    def _convert_codal_data_frame(self, data, file):
        max_attempts = 3  # تعداد دفعات تلاش مجدد
        delay = 10

        with open("keys.json", "r", encoding="utf-8") as f:
            keys_dict = json.load(f)

        required_keys = keys_dict["صورت_سود_و_زیان"]

        driver = self._create_driver()
        for i ,( index ,row) in enumerate(data.iterrows()):
            attempt = 0
            if i %20 ==0 and i!=0:
                driver.quit()
                time.sleep(delay)
                driver = self._create_driver()
            if not self.valid_title(row['title']):
                continue
            driver.get("https://codal.ir"+row['link'])
            print("https://codal.ir"+row['link'])
            while attempt < max_attempts:
                try:
                    wait = WebDriverWait(driver, 120)
                    try:
                        dropdown_element = wait.until(EC.presence_of_element_located(
                            (By.XPATH, "//select")
                        ))
                        dropdown = Select(dropdown_element)
                        dropdown.select_by_value("1")
                    except Exception as e:
                        pass

                    wait.until(
                        EC.visibility_of_element_located((By.XPATH, "//table | //app-table"))
                    )
                    tables = driver.find_elements(By.XPATH, "//table | //app-table")
                    target_table = None
                    for t in tables:
                        table_text = t.get_attribute("innerText")
                        table_text = NormalizePersianTextUtilities.normalize_fa(table_text)

                        if all(self._group_exists(table_text, group) for group in required_keys):
                            html = t.get_attribute('outerHTML')
                            target_table = BeautifulSoup(html, "html.parser")
                            break
                    if target_table:
                        print("جدول موردنظر پیدا شد:")
                        title_row = NormalizePersianTextUtilities.normalize_fa(row['title'])
                        new_file_name = self._get_name_symbol(file)
                        date_title = np.array_str(row['date_title'])
                        text_check = title_row.find(NormalizePersianTextUtilities.normalize_fa('اصلاحیه'))
                        audit_check = title_row.find(NormalizePersianTextUtilities.normalize_fa('حسابرسی شده'))


                        new_file_name = new_file_name + NumberUtilities.convert_number_to_english(
                            date_title.replace('/', '_'))
                        new_file_name = new_file_name + f"_{index}_{i}"
                        if text_check != -1:
                            new_file_name = new_file_name + '_es'

                        if audit_check != -1:
                            new_file_name = new_file_name + '_audit'
                        self._data_read(target_table, new_file_name)
                        time.sleep(random.uniform(10, 30))
                    else:
                        print("جدول با کلیدهای مشخص پیدا نشد!")

                    break
                except TimeoutException:
                    driver.quit()
                    time.sleep(delay)
                    driver = self._create_driver()
                    attempt += 1
                    print(f"خطا: جدول بارگذاری نشد! تلاش مجدد {attempt}/{max_attempts}")
                    driver.get("https://codal.ir"+row['link'])  # صفحه را دوباره بارگذاری کن
        driver.quit()



