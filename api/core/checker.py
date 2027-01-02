import asyncio
import aioping
import socket

from api.core.database import (
    db_getall
)

from sh.redis import (
    redissession
)

last_fails = {}

async def get_ip(address: str) -> str:
    info = await asyncio.get_running_loop().getaddrinfo(address, 0)
    ipv4 = [i[4][0] for i in info if i[0] == socket.AF_INET]
    if ipv4:
        return ipv4[0]
    return info[0][4][0]

async def service_ping(id: str, address: str, name: str):
    try:
        await aioping.ping(await get_ip(address))
        status = 'up'
    except socket.gaierror as error:
        # EAI_AGAIN means DNS did not answer, so the domain may still exist
        status = 'down' if error.errno == socket.EAI_AGAIN else 'notfound'
    except UnicodeError:
        status = 'notfound'
    except Exception as error:
        status = 'down'
        if not isinstance(error, TimeoutError):
            print(f'Ping error: {id} | {address} | {name} | {error!r}')

    servicestatus = await redissession.get(f'service:{id}:{name}')

    if status == 'up':
        last_fails.pop(id, None)
    else:
        last_fails[id] = (last_fails.get(id, []) + [status])[-3:]
        if len(last_fails[id]) < 3:
            return
        if servicestatus in ('down', 'notfound') and len(set(last_fails[id])) > 1:
            return

    if servicestatus != status and id in await db_getall():
        await redissession.set(f'service:{id}:{name}', status)
        if status == 'up':
            print(f'Ping OK: {id} | {address} | {name}')
        elif status == 'down':
            print(f'Service is down {id} | {address} | {name}')
        elif status == 'notfound':
            print(f'Service is not found {id} | {address} | {name}')


async def check_services():
    data = await db_getall()
    await redissession.set('checker', 'ok', ex=120)

    async for key in redissession.scan_iter(match='service:*'):
        if key.split(':')[1] not in data:
            await redissession.delete(key)

    tasks = [service_ping(id, service['address'], service['name']) for id, service in data.items()]
    for result in await asyncio.gather(*tasks, return_exceptions=True):
        if isinstance(result, Exception):
            print(f'Checker error: {result!r}')


async def checker():
    while True:
        try:
            await check_services()
        except Exception as error:
            print(f'Checker error: {error!r}')
        await asyncio.sleep(10)