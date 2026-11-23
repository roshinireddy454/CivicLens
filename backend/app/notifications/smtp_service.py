import smtplib
from email.mime.text import MIMEText

from app.notifications.base import EmailService


class SMTPEmailService(EmailService):
    def __init__(self, host: str, port: int, username: str, password: str, from_email: str, use_tls: bool = True):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.from_email = from_email
        self.use_tls = use_tls

    def send(self, to_email: str, subject: str, body: str) -> None:
        message = MIMEText(body)
        message["Subject"] = subject
        message["From"] = self.from_email
        message["To"] = to_email

        with smtplib.SMTP(self.host, self.port, timeout=10) as server:
            if self.use_tls:
                server.starttls()
            server.login(self.username, self.password)
            server.sendmail(self.from_email, [to_email], message.as_string())
