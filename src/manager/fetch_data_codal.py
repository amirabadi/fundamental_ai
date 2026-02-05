import pandas as pd
import re
import os
from src.infrastructure.webserviceclient.fetch_data_webservice_client import FetchDataWebServiceClient
from src.infrastructure.io.toml_file_reading import TomlFileReading

class FetchDataCodal:

    def __init__(self):
        toml_file_reading = TomlFileReading()
        symbols = toml_file_reading.read_file("companies.toml")
        self.symbol_list = symbols["companies"]["petro"]
        self.df_all = pd.DataFrame()

    def fetch_codal_data(self):
        all_dfs=[]
        fetch_data_webservice_client =FetchDataWebServiceClient()
        for key,value in self.symbol_list.items() :
            #for i in range(1380,1405):
            df_symbol = fetch_data_webservice_client.fetch_codal_webservice_call(value)
            if not df_symbol.empty :
                all_dfs.append(df_symbol)
            if all_dfs:
                self.df_all = pd.concat(all_dfs,ignore_index=True)
            self.df_all.to_parquet(f'src/data/parq/financial_{key}.parquet',engine='pyarrow')
            all_dfs = []
        return self.df_all