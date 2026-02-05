import re
from src.infrastructure.io.toml_file_reading import TomlFileReading
def test_extract_date():
    text ='آگهی دعوت به مجمع عمومی عادی سالیانه نوبت دوم دوره ۱۲ ماهه منتهی به  ۱۴۰۴/۰۶/۳۱(حضوری و الکترونیکی)'
    patt =re.compile(r'\d{4}/\d{2}/\d{2}')

    assert (patt.findall(text))
    print(patt.findall(text))

def test_read_toml_file():
    file_read= TomlFileReading()
    tt = file_read.read_file("../application_service.toml")
    print(tt)

def test_or():
    i=1
    j=2
    if i==1 or j==2:
        print(i)
