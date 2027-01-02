import asyncio

import json

import aiofiles

from html import (
    escape
)

from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramRetryAfter
)

from redis.exceptions import (
    RedisError
)

from sh.redis import (
    redissession
)

from pathlib import ( 
    Path
)

from bot.config import (
    ADMINID
)

lang_cfg_path = Path('data/lang.json')

alerts_path = Path('data/alerts.json')

def SaveJson(path, data):
    tmp_path = Path(f'{path}.tmp')
    tmp_path.write_text(json.dumps(data, ensure_ascii=False, indent=4), encoding='utf-8')
    tmp_path.replace(path)

async def GetUserLang():
    lang = 'en'
    if lang_cfg_path.is_file():
        try:
            async with aiofiles.open(lang_cfg_path, 'r', encoding='utf-8') as file:
                data = await file.read()
                data = json.loads(data)
                if data['lang'] in ('en', 'ru', 'fr', 'ch'):
                    lang = data['lang']
        except (ValueError, KeyError, TypeError):
            print('lang.json is damaged, using English')
    return lang

DownNow = {}

MissedChecks = 0

async def GetDownNow():
    if alerts_path.is_file():
        try:
            async with aiofiles.open(alerts_path, 'r', encoding='utf-8') as file:
                data = await file.read()
                DownNow.update(json.loads(data))
        except (ValueError, TypeError):
            print('alerts.json is damaged, old alerts are forgotten')

async def SendAlert(bot, text):
    try:
        await bot.send_message(ADMINID, text, parse_mode='HTML')
    except TelegramRetryAfter as error:
        await asyncio.sleep(error.retry_after)
        raise
    except TelegramBadRequest as error:
        print(f'Alert error: {error!r}')
        return False
    return True

async def CheckMonitoring(bot, CurLang):
    global MissedChecks

    try:
        alive = await redissession.exists('checker')
    except RedisError as error:
        print(f'Redis error: {error!r}')
        alive = 0

    if alive:
        MissedChecks = 0
        if 'checker' in DownNow:
            if CurLang == 'en':
                text = '✅ Monitoring is working again!'
            elif CurLang == 'ru':
                text = '✅ Мониторинг снова работает!'
            elif CurLang == 'fr':
                text = '✅ La surveillance fonctionne à nouveau !'
            elif CurLang == 'ch':
                text = '✅ 监控已恢复正常！'
            if await SendAlert(bot, text):
                del DownNow['checker']
                SaveJson(alerts_path, DownNow)
        return True

    MissedChecks += 1
    if MissedChecks >= 6 and (not 'checker' in DownNow):
        if CurLang == 'en':
            text = '💀 Warning! Monitoring is not working, services are not being checked!'
        elif CurLang == 'ru':
            text = '💀 Внимание! Мониторинг не работает, сервисы не проверяются!'
        elif CurLang == 'fr':
            text = '💀 Attention ! La surveillance ne fonctionne plus, les services ne sont pas vérifiés !'
        elif CurLang == 'ch':
            text = '💀 注意！监控已停止工作，服务暂时无法检查！'
        if await SendAlert(bot, text):
            DownNow['checker'] = 'down'
            SaveJson(alerts_path, DownNow)
    return False

async def CheckServices(bot, CurLang):
    servicelist = [key async for key in redissession.scan_iter(match='service:*')]

    if servicelist:
        statuses = await redissession.mget(servicelist)

        for key, status in zip(servicelist, statuses):
            keylist = key.split(':', 2)
            id = keylist[1]
            name = escape(keylist[2])
            if status == 'down' and DownNow.get(id) != status:
                if CurLang == 'en':
                    text = f'⚠️ Warning! Service <code>{name}</code> is down!'
                elif CurLang == 'ru':
                    text = f'⚠️ Внимание! Сервис <code>{name}</code> лежит!'
                elif CurLang == 'fr':
                    text = f'⚠️ Attention ! Le service <code>{name}</code> est tombé !'
                elif CurLang == 'ch':
                    text = f'⚠️ 注意！服务 <code>{name}</code> 挂了！'
                if await SendAlert(bot, text):
                    DownNow[id] = status
                    SaveJson(alerts_path, DownNow)
            elif status == 'notfound' and DownNow.get(id) != status:
                if CurLang == 'en':
                    text = f'🤷‍♂️ Warning! Service <code>{name}</code> not found!'
                elif CurLang == 'ru':
                    text = f'🤷‍♂️ Внимание! Сервис <code>{name}</code> не найден!'
                elif CurLang == 'fr':
                    text = f'🤷‍♂️ Attention ! Le service <code>{name}</code> est introuvable !'
                elif CurLang == 'ch':
                    text = f'🤷‍♂️ 注意！服务 <code>{name}</code> 未找到！'
                if await SendAlert(bot, text):
                    DownNow[id] = status
                    SaveJson(alerts_path, DownNow)
            elif status == 'up' and id in DownNow:
                if CurLang == 'en':
                    text = f'✅ Service <code>{name}</code> is up again!'
                elif CurLang == 'ru':
                    text = f'✅ Сервис <code>{name}</code> снова работает!'
                elif CurLang == 'fr':
                    text = f'✅ Le service <code>{name}</code> est de nouveau en ligne !'
                elif CurLang == 'ch':
                    text = f'✅ 服务 <code>{name}</code> 已恢复！'
                if await SendAlert(bot, text):
                    del DownNow[id]
                    SaveJson(alerts_path, DownNow)

async def service_checker(bot):
    await GetDownNow()

    while True:
        try:
            CurLang = await GetUserLang()
            if await CheckMonitoring(bot, CurLang):
                await CheckServices(bot, CurLang)
        except Exception as error:
            print(f'Checker error: {error!r}')
        await asyncio.sleep(10)


