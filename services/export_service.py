import csv


def export_history(path, rows):
    # Prevent spreadsheet formula interpretation of user-controlled expressions.
    def safe(text):
        return "'"+text if text.lstrip().startswith(('=', '+', '-', '@')) or text.startswith(('\t','\r','\n')) else text
    with open(path,'w',newline='',encoding='utf-8-sig') as file:
        writer=csv.writer(file)
        writer.writerow(['Expression','Result','Angle mode','Timestamp'])
        writer.writerows((safe(expr),result,mode,date) for expr,result,mode,date in rows)
