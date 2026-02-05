import pandas as pd

from src.utility.normalize_persian_text_utilities import NormalizePersianTextUtilities


def test_extract_date():
    re = pd.read_parquet('../src/data/parq/arrangement/financial_shebandar.parquet', engine='pyarrow')
    for i ,( index ,row) in enumerate(re.iterrows()):
        if NormalizePersianTextUtilities.normalize_fa(row['title']).find(NormalizePersianTextUtilities.normalize_fa('پیش بینی'))!=-1:
            print(index)

def test_write_data():
    data = {
            "calories": [420, 380, 390],
            "duration": [50, 40, 45]
        }
    df = pd.DataFrame(data)
    df.to_parquet(f'../src/data/financial_test.parquet',engine='pyarrow')

