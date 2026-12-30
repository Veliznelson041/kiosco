import os
import threading

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

import webview
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application
from waitress import create_server

call_command("migrate", interactive=False)

server = create_server(get_wsgi_application(), host="127.0.0.1", port=8765)
threading.Thread(target=server.run, daemon=True).start()

webview.create_window("Sistema Kiosco", "http://127.0.0.1:8765")
webview.start()