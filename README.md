# DownCatcher Telegram Bot

DownCatcher is a bot that automatically pings all your added services and notifies you if one (or all) of them goes down. When a service comes back, the bot tells you about it too.

![](./assets/notify.png)

You can simply add and delete your services via a convenient menu inside the bot.

![](./assets/menu.png)

The bot supports ``4`` different languages!

![](./assets/langs.png)

> **Warning:** This bot isn't created for multi-user environments. It has only ``1`` admin: the person whose ``ADMIN_USERID`` is in ``.env``. Only this person can use the bot and get notifications, everyone else is ignored.

# What ping can and can't tell you
___
- The bot notifies you after ``3`` failed checks in a row, so it takes about a minute.
- Ping only shows that the server is alive. If your site or app crashed but the server still works, the bot won't notice it.
- Some servers block ping, so the bot will always think that they are down.
- Some networks answer ping for any address, even if it doesn't exist, and then all services look up. To check yours, add ``192.0.2.1``: nobody uses this address, so in about a minute the bot must say that it's down.
- ``localhost`` is the container of the bot itself, not your server, so it's always up.
- If an address has only IPv6, you need to enable IPv6 in Docker, otherwise the service will always be down.
- If the server with the bot loses its network, all services will look down. And if this server turns off, nobody will notify you.

# Quick start with Docker
___
1. Clone repository
   ```bash
    git clone https://github.com/strix0ff-io/DownCatcher-TGBot.git
    cd DownCatcher-TGBot
   ```
2. Clone env

   Linux:
   ```bash
    cp .env.example .env
   ```
   Windows:
   ```bash
    copy .env.example .env
   ```
3. Setup ```.env``` file

   ```
   # API

   APIPORT = # Port of FastAPI inside Docker (Default 8000)
   DBNAME = # Only file name without ".db" (Example: services)
   APIKEY = # At least 16 characters, the command for generating it is below

   # BOT

   BOTTOKEN = # Create any bot here -> @BotFather, and paste its token
   ADMIN_USERID = # Your personal account userid, you can get it here -> @userinfobot
   ```

   This command generates a good ``APIKEY``:
   ```bash
    docker run --rm python:3.11.18-slim python -c "import secrets; print(secrets.token_hex(32))"
   ```

4. Build and start docker containers
   ```bash
    docker compose up -d --build
   ```
5. Send ```/start``` to your bot and enjoy!

If the bot doesn't answer, the reason is usually in the logs:
```bash
docker compose logs
```

# Updating
___
If you still use the old version without the ``data`` folder, go to [Moving from the old version](#moving-from-the-old-version) first.

Versions of Python, Redis and main libraries are fixed in this repository, so they get updated only together with it:
```bash
git pull
docker compose up -d --build
```

# Moving from the old version
___
Now the bot keeps the database and the language in the ``data`` folder. If you used the bot before, move your files there **before** you start the new version.

1. Stop the bot
   ```bash
    docker compose down
   ```
2. Download the new version
   ```bash
    git pull
   ```
3. Move your files (these commands work on Linux and in PowerShell). If your ``DBNAME`` isn't ``services``, change the file name
   ```bash
    mkdir data
    mv services.db data
    mv lang.json data
   ```
4. Check ``.env``: ``APIKEY`` must have at least ``16`` characters, and ``REDISPORT`` can be deleted
5. Start the bot
   ```bash
    docker compose up -d --build
   ```