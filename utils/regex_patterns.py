import re

PHONE_PATTERN = re.compile(r'(\+?\d[\d\s\-]{8,15})')
EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
