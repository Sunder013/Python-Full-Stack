import os
import smtplib
from email.message import EmailMessage
def send_mail(to,subject,body):
    try:
        obj=smtplib.SMTP_SSL('smtp.gmail.com',465) #creating an obj for gmail
        obj.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
        msg=EmailMessage()
        msg['From']=os.environ['SMTP_USER']
        msg['TO']=to
        msg['SUBJECT']=subject
        msg.set_content(body)
        obj.send_message(msg)
        print('Email sent')
        obj.close()
    except Exception as e:
        print('ERROR in Email connection',str(e))