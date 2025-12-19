import toml
import requests
import pandas as pd
import time
import re


class FetchDataWebServiceClient:
    def __init__(self):
        app_config = toml.load("../application_service.toml")
        self.codal_link = app_config["codal_link"]
        symbols = toml.load("../companies.toml")
        self.symbol_list = symbols["companies"]["petro"]
        self.df_all = pd.DataFrame()


    def _fetch_codal_webservice_call(self,symbol,year='1403',delay=10):
        df_list = []
        page = 1
        while True:
            params = {
                "Symbol": symbol,
                "Audited": "true",
                "ReportType": "1",
                "Year": year,
                "PageNumber": page,
                "Mains": "true",
                "Childs": "false",
                "NotAudited": "false",
                "IsNotAudited": "false",
                "Length": "12"
            }
            response = requests.get(url=self.codal_link.get('url'), params=params, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            codal_data = response.json()
            letters = codal_data.get('Letters',[])
            if not letters:
                break
            temp_df = pd.DataFrame(codal_data)
            temp_df['Symbol'] = symbol
            df_list.append(temp_df)
            page += 1
            time.sleep(delay)
        if df_list:
            return pd.concat(df_list,ignore_index=True)
        return pd.DataFrame()

    def _convert_codal_data_frame(self,data):
        patt = re.compile(r'\d{4}/\d{2}/\d{2}')
        new_list = []
        for row in data['Letters'] :
            title = row['Title']
            date_title =patt.findall(title)
            link = row['AttachmentUrl']
            symbol = row['Symbol']
            new_list.append({'symbol':symbol, 'title': title,'date_title':date_title, 'link': link})
        df = pd.DataFrame(new_list)
        return df

    def fetch_codal_data(self):
        all_dfs=[]
        for key,value in self.symbol_list.items() :
            df_symbol = self._fetch_codal_webservice_call(value)
            if not df_symbol.empty :
                all_dfs.append(df_symbol)
        if all_dfs:
            self.df_all = pd.concat(all_dfs,ignore_index=True)
        self.df_all.to_parquet('financial_index.parquet')
        return self.df_all
