import smtplib
from email.message import EmailMessage
def send_email(to,body,subject):
    server=smtplib.SMTP_SSL('smtp.gmail.com',465)
    server.login("amulyan83@gmail.com","nkbr lary tznf zxih")
    #login to the email server
    msg = EmailMessage()
    msg['From'] = "amulyan83@gmail.com" 
    msg['To'] = to
    msg['Subject'] = subject
    msg.set_content(body)
    server.send_message(msg)
    server.close()