from mail_templated import EmailMessage
from accounts.api.utils import EmialThreading
from django.conf import settings

DEFAULT_FROM_EMAIL = settings.DEFAULT_FROM_EMAIL

def send_email(template_name, contenxt:{}, to:[]):
    email = EmailMessage(template_name=template_name, context=contenxt, from_email=DEFAULT_FROM_EMAIL, to=to)
    
    EmialThreading(email_obj=email).start()