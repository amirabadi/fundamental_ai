import requests
import pandas as pd
import time
from src.infrastructure.io.toml_file_reading import TomlFileReading



class FetchDataWebServiceClient:
    def __init__(self):
        toml_file_reading = TomlFileReading()
        app_config = toml_file_reading.read_file("application_service.toml")
        self.codal_link = app_config["codal_link"]



    def fetch_codal_webservice_call(self,symbol,delay=10):
        df_list = []
        page = 1
        while True:
            params = {
                "Symbol": symbol,
                "Audited": "true",
                "ReportType": "1",
                #"Year": year,
                "PageNumber": page,
                "Mains": "true",
                "Childs": "false",
                "NotAudited": "true",
                "IsNotAudited": "true",
                "Consolidatable": "true",
                "NotConsolidatable": "true",
                "Publisher": "false",
                "FromDate":'1394/01/01'
                #"Length": "12"
            }
            response = requests.get(url=self.codal_link.get('url'), params=params,timeout=self.codal_link.get("time_out"), headers={"User-Agent": "Mozilla/5.0"})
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




