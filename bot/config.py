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

BOTTOKEN = getenv('BOTTOKEN')
ADMINID = getenv('ADMIN_USERID', '')
APIKEY = getenv('APIKEY')
APIPORT = getenv('APIPORT')

if not ADMINID.isdigit():
    exit('ADMIN_USERID in .env must be a number, you can get it here -> @userinfobot')