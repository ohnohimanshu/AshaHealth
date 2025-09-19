import os
from vercel_serverless_wsgi import handle
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
from config.wsgi import application
def handler(event, context):
    return handle(event, context, application)