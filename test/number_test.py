def test_convert_number():
    persian_string='shapna["۱۴۰۴_۰۶_۳۱"]'

    persian_to_english = {
        '۰': '0',
        '۱': '1',
        '۲': '2',
        '۳': '3',
        '۴': '4',
        '۵': '5',
        '۶': '6',
        '۷': '7',
        '۸': '8',
        '۹': '9'
    }

    english_string = ''.join(persian_to_english.get(char, char) for char in persian_string)

    print(english_string)
