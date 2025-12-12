from src.fetch_data import FetchData


def fetch_codal_data():
    fetch=FetchData()
    return fetch.fetch_codal_data()


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    data=fetch_codal_data()
    data.get("Letters", [])
    print(data.get("Letters", []))