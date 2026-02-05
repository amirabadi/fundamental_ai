import re

class NormalizePersianTextUtilities:

    @staticmethod
    def normalize_fa(persian_text) :
        if not persian_text:
            return ""
        replacements = {
            "ي": "ی",
            "ك": "ک",
            "ۀ": "ه",
            "ة": "ه",
            "ؤ": "و",
            "إ": "ا",
            "أ": "ا",
            "آ": "ا",
        }
        for src, dst in replacements.items():
            persian_text = persian_text.replace(src, dst)
        # حذف فاصله، نیم‌فاصله، پرانتز، خط تیره
        persian_text = re.sub(r"[()\-\u200c\s]", "", persian_text)

        return persian_text