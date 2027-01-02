from os import (
    getenv
)

from sys import (
    exit
)

from dotenv import (
    load_dotenv
)

load_dotenv()

PORT = getenv('APIPORT', '')
DBNAME = getenv('DBNAME', '')
APIKEY = getenv('APIKEY', '')

if not PORT.isdigit():
    exit('APIPORT in .env must be a number (Example: 8000)')

if not DBNAME or DBNAME.startswith('#'):
    exit('DBNAME in .env is empty, paste only file name without ".db" there (Example: services)')

if len(APIKEY) < 16 or APIKEY.startswith('#') or not APIKEY.isascii():
    exit('APIKEY in .env is empty, shorter than 16 characters, has non-latin letters or is still the text from .env.example. Generate a new one, the command is in README')