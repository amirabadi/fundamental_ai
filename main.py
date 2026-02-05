from src.manager.fetch_data_codal import FetchDataCodal
from src.manager.arrangement_columnar import ArrangementColumnar
from src.manager.fetch_info_codal import FetchInfoCodal


def fetch_codal_data():
    fetch = FetchDataCodal()
    return fetch.fetch_codal_data()

def fetch_codal_info():
    fetch = FetchInfoCodal()
    return fetch.fetch_codal_info()


if __name__ == '__main__':
   #  data = fetch_codal_data()
   #  change_data_columnar = ArrangementColumnar()
   #  change_data_columnar.arrangement_col()
   data = fetch_codal_info()
