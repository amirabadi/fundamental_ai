import re
def test_extract_date():
    text ='آگهی دعوت به مجمع عمومی عادی سالیانه نوبت دوم دوره ۱۲ ماهه منتهی به  ۱۴۰۴/۰۶/۳۱(حضوری و الکترونیکی)'
    patt =re.compile(r'\d{4}/\d{2}/\d{2}')

    assert (patt.findall(text))
    print(patt.findall(text))