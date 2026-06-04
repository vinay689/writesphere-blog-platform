import os
import django
from django.template.loader import render_to_string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

try:
    content = render_to_string('explore.html')
    print(f"RENDERED_LENGTH: {len(content)}")
    print("FIRST_100_CHARS:", content[:100])
except Exception as e:
    print(f"ERROR: {e}")
