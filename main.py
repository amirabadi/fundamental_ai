from infrastructure.webserviceclient.fetch_data_webservice_client import FetchDataWebServiceClient


def fetch_codal_data():
    fetch=FetchDataWebServiceClient()
    return fetch.fetch_codal_data()


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    data=fetch_codal_data()

    print(data.get("Letters", []))