import requests

from TypeReportEnum import TypeReportEnum
from src.infrastructure.io.toml_file_reading import TomlFileReading

class FetchInfoWebserviceClient:
    def __init__(self):
        toml_file_reading = TomlFileReading()
        app_config = toml_file_reading.read_file("../application_service.toml")
        self.codal_link = app_config["codal_link"]

    def _get_report_webservice_client(self,report_url,type_report):
        requests.get(report_url)

    def fetch_report_data(self, report_url):
        self._get_report_webservice_client(report_url,TypeReportEnum.PROFIT_AND_LOSS_STATEMENT.value)