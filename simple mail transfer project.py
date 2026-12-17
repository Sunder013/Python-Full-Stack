"""Local email OTP exercise. Set SMTP_USER and SMTP_PASSWORD before running."""
import os
import secrets
import smtplib
import ssl
from email.message import EmailMessage

def main():
    code = f"{secrets.randbelow(1000000):06d}"
    message = EmailMessage()
    message["From"] = os.environ["SMTP_USER"]
    message["To"] = input("Test email address: ").strip()
    message["Subject"] = "Your test verification code"
    message.set_content(f"Verification code: {code}")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as smtp:
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        smtp.send_message(message)
    for _ in range(3):
        if input("Code: ").strip() == code:
            print("Verified")
            return
        print("Incorrect code")

if __name__ == "__main__":
    main()
