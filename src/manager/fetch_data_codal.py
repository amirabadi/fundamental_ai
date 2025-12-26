import pandas as pd
import re
from src.infrastructure.webserviceclient.fetch_data_webservice_client import FetchDataWebServiceClient
from src.infrastructure.io.toml_file_reading import TomlFileReading
class fetch_data_codal:

    def __init__(self):
        toml_file_reading = TomlFileReading()
        symbols = toml_file_reading.read_file("../../../companies.toml")
        self.symbol_list = symbols["companies"]["petro"]
        self.df_all = pd.DataFrame()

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
        fetch_data_webservice_client =FetchDataWebServiceClient()
        for key,value in self.symbol_list.items() :
            df_symbol = fetch_data_webservice_client.fetch_codal_webservice_call(value)
            if not df_symbol.empty :
                all_dfs.append(df_symbol)
        if all_dfs:
            self.df_all = pd.concat(all_dfs,ignore_index=True)
        self.df_all.to_parquet('financial_index.parquet')
        return self.df_all