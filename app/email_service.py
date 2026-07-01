import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


def send_email(subject: str, body: str) -> bool:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = os.getenv("EMAIL_FROM")
    message["To"] = os.getenv("EMAIL_TO")
    message.set_content(body)

    try:
        with smtplib.SMTP(
            os.getenv("EMAIL_HOST"),
            int(os.getenv("EMAIL_PORT", "587"))
        ) as smtp:
            smtp.starttls()
            smtp.login(
                os.getenv("EMAIL_USERNAME"),
                os.getenv("EMAIL_PASSWORD")
            )
            smtp.send_message(message)

        return True

    except Exception as e:
        print("Email send failed:", e)
        return False
    
def send_email_with_settings(settings, subject: str, body: str) -> bool:
    import smtplib
    from email.message import EmailMessage

    if not settings.gmail_address or not settings.gmail_app_password:
        print("Gmail settings missing.")
        return False

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.gmail_address
    message["To"] = settings.gmail_address
    message.set_content(body)

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
            smtp.starttls()
            smtp.login(
                settings.gmail_address,
                settings.gmail_app_password
            )
            smtp.send_message(message)

        return True

    except Exception as e:
        print("Email send failed:", e)
        return False