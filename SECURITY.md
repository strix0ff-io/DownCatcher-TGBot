# Security

DownCatcher was made entirely by a human. Me :)

Later I decided to find out how safe it really is, so I did a security audit with the help of AI. It found quite a lot, and all fixes for those problems were made by AI too. I think it's fair to tell you about it.

# What was checked and what got better
___
The audit went through all the code, the Docker files, the libraries and the git history. No tokens or keys were found in this repository.

The main changes:

- On a server with a public IP, Redis and the API were open to the whole internet. Now only the bot's own containers can reach them.
- The API doesn't start if your ``APIKEY`` is empty, too short or just copied from the example.
- Each container gets only the settings it needs, and ``.env`` doesn't get into the Docker image anymore.
- One wrong address or a short network problem could silently stop all monitoring. Now it keeps going, and if it does stop, the bot tells you.
- Service names with symbols like ``<`` don't break the bot's messages anymore.

Some smaller things are left for later, so please don't think of the bot as unbreakable.

# How to run it safely
___
- Don't add ``ports`` for Redis or the API to ``docker-compose.yml``. The bot works without them, and Docker opens ports even if your firewall (``ufw``) blocks them.
- Did you run an older version on a server with a public IP? Get a new token from @BotFather and generate a new ``APIKEY``.
- Don't show anyone your ``.env`` and the ``data`` folder. The first one has your token, the second one has the addresses of your services.
- Update the bot from time to time, new versions of Redis and the libraries come only with updates of this repository.

# Found a problem?
___
Tell me about it privately with [this form](https://github.com/strix0ff-io/DownCatcher-TGBot/security/advisories/new). You need a GitHub account, and other people won't see your message.

Please don't describe such problems in issues, they are public. And never send anyone your token, ``APIKEY`` or ``.env``, I don't need them either.