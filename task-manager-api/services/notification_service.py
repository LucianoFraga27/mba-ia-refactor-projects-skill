import logging
import smtplib

from config.settings import Settings

logger = logging.getLogger(__name__)


class NotificationService:
    """Sends e-mail notifications. Does nothing until SMTP_USER and SMTP_PASSWORD are configured."""

    def __init__(self, settings=Settings):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD

    @property
    def enabled(self):
        return bool(self.user and self.password)

    def send_email(self, to, subject, body):
        if not self.enabled:
            logger.info('e-mail skipped (SMTP not configured): %s', subject)
            return False
        try:
            server = smtplib.SMTP(self.host, self.port, timeout=10)
            server.starttls()
            server.login(self.user, self.password)
            server.sendmail(self.user, to, f"Subject: {subject}\n\n{body}")
            server.quit()
            logger.info('e-mail sent: %s', subject)
            return True
        except (smtplib.SMTPException, OSError):
            logger.exception('could not send e-mail: %s', subject)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f"Prioridade: {task.priority}\nStatus: {task.status}")
        return self.send_email(user.email, subject, body)
