import pandas as pd
from os import listdir
from os.path import isfile,join
import re

class ArrangementColumnar:

    def arrangement_col(self):
        mypath = 'src/data/parq/'
        only_file = [f for f in listdir(mypath) if isfile(join(mypath, f))]
        for file in only_file:
            self._convert_codal_data_frame(mypath , file)


    def _convert_codal_data_frame(self, mypath , file):
        mypath_file = join(mypath, file)
        data = pd.read_parquet(mypath_file)
        patt = re.compile(r'\d{4}/\d{2}/\d{2}')
        new_list = []
        for row in data['Letters']:
            title = row['Title']
            date_title = patt.findall(title)
            company_name=row['CompanyName']
            excel_url=row['ExcelUrl']
            pdf_url=row['PdfUrl']
            publish_date_time = row['PublishDateTime']
            sent_date_time = row['SentDateTime']
            attachment_url = row['AttachmentUrl']
            link = row['Url']
            symbol = row['Symbol']
            new_list.append({'symbol': symbol,'company_name':company_name, 'title': title, 'date_title': date_title,'excel_url':excel_url,
                             'pdf_url':pdf_url,'publish_date_time':publish_date_time,'sent_date_time':sent_date_time,
                             'attachment_url':attachment_url,'link': link})

        df = pd.DataFrame(new_list)
        df.to_parquet(f'src/data/parq/arrangement/{file}', engine='pyarrow')
