import requests
import pandas as pd
from bs4 import BeautifulSoup

from src.TypeReportEnum import TypeReportEnum
from src.infrastructure.io.toml_file_reading import TomlFileReading

class FetchInfoWebserviceClient:
    def __init__(self):
        toml_file_reading = TomlFileReading()
        app_config = toml_file_reading.read_file("../application_service.toml")
        self.codal_link = app_config["codal_link"]

    def _make_columns_unique(columns):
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

    def _extract_headers_from_th(rows):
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

    def _is_header_like(row):
        texts = [td.get_text(strip=True) for td in row.find_all("td")]
        if not texts:
            return False
        numeric_ratio = sum(t.replace(',', '').isdigit() for t in texts) / len(texts)
        return numeric_ratio < 0.3

    def _get_report_webservice_client(self,report_url,type_report):
        requests.get(report_url)
        has_header = True
        with open("../html.json", encoding="utf-8") as f:
            js = f.read()
        soup = BeautifulSoup(json_data['html'], 'html.parser')
        thead = soup.find("thead")
        headers = []
        rows = soup.find_all("tr")
        header_map = {}  # موقعیت ستون -> متن
        max_cols = 0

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

        for col in range(max_cols):
            # پیدا کردن اولین مقدار غیر None در ستون
            header_texts = []
            for row in range(len(rows)):
                if (row, col) in header_map:
                    header_texts.append(header_map[(row, col)])
            headers.append(" | ".join(header_texts))  # اگر چند سطح داشته باشه با | جدا می‌کنیم
        print("Headers:", headers)

        # --- استخراج داده‌ها ---
        data = []
        # نگهداری موقعیت‌های پر شده توسط rowspan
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

        unique_header = self._make_columns_unique(headers)
        df = pd.DataFrame(data, columns=unique_header)
        df.to_parquet('s.parquet', engine='pyarrow')

    def fetch_report_data(self, report_url):
        self._get_report_webservice_client(report_url,TypeReportEnum.PROFIT_AND_LOSS_STATEMENT.value)