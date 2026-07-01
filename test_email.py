import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()

message = EmailMessage()
message["Subject"] = "Smart Reminder Test"
message["From"] = os.getenv("EMAIL_FROM")
message["To"] = os.getenv("EMAIL_TO")
message.set_content("If you receive this email, Gmail SMTP works.")

with smtplib.SMTP(os.getenv("EMAIL_HOST"), int(os.getenv("EMAIL_PORT"))) as smtp:
    smtp.starttls()
    smtp.login(os.getenv("EMAIL_USERNAME"), os.getenv("EMAIL_PASSWORD"))
    smtp.send_message(message)

print("Email sent.")