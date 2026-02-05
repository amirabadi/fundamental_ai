from os import listdir
from os.path import isfile,join


def test_get_list_file():
    mypath='../src/data/parq/'
    only_file = [f for f in listdir(mypath) if isfile(join(mypath,f))]


def test_get_symbol():
    file ='financial_shapna.parquet'
    print(file[10:].split('.')[0])