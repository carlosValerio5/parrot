import smtplib
from email.mime.text import MIMEText

from .config import Settings
from .models import Assignment


def send_digest(settings: Settings, assignments: list[Assignment]) -> None:
    if not assignments:
        return

    ordered = sorted(assignments, key=lambda a: a.due_date)
    lines = [f"- {a.due_date.isoformat()}  [{a.course}] {a.title}" for a in ordered]
    body = "Pending homework:\n\n" + "\n".join(lines)

    msg = MIMEText(body)
    msg["Subject"] = f"Homework reminder: {len(assignments)} pending"
    msg["From"] = settings.email_from
    msg["To"] = settings.email_to

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.email_from, [settings.email_to], msg.as_string())
