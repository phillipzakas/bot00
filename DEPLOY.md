# Host bot00 yourself

One small server runs everything at **https://bot.container23.com**:

- **the app** your phone opens (`app/`)
- **the API** the app calls, with your own model keys kept on the server
- **the robot relay**, which your phone and the robot's chip both connect to

The code is [server/server.mjs](server/server.mjs). Your main site at container23.com stays where it is, on GoDaddy. Only the `bot` subdomain points at this server.

## What you need

| what | where | about |
|---|---|---|
| A small Linux server (VPS), Ubuntu 24.04 | Hetzner (CX22), DigitalOcean, Vultr or Linode | $5 a month. The smallest size is plenty. |
| Your domain's DNS | GoDaddy, where container23.com is | free |
| A model key | [openrouter.ai](https://openrouter.ai/keys), or your own OpenAI-compatible server | pay as you go |
| Optional: speech-to-text key, so the robot can hear you | [Groq](https://console.groq.com/keys) or DeepInfra, or your own whisper server | pennies |

GoDaddy's website hosting can't run this server, because the robot needs a connection that stays open. So the subdomain points at the VPS instead.

## 1. Rent the server

Create an Ubuntu 24.04 server with your provider and add your SSH key. Note its **IPv4 address**.

## 2. Point bot.container23.com at it

In GoDaddy: **My Products → container23.com → DNS → Add New Record**:

- Type `A`, Name `bot`, Value = the server's IPv4 address, TTL 600

Leave every other record alone, so your main site keeps working. Wait until this prints the server's address, usually a few minutes:

```bash
dig +short bot.container23.com
```

## 3. Install Node and Caddy on the server

SSH in as root, then run:

```bash
apt update && apt -y upgrade && apt -y install curl git debian-keyring debian-archive-keyring apt-transport-https ufw
```

```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && apt -y install nodejs
```

```bash
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list && apt update && apt -y install caddy
```

```bash
ufw allow OpenSSH && ufw allow 80 && ufw allow 443 && ufw --force enable
```

## 4. Get the code and set your keys

```bash
useradd --system --home /opt/bot00 --shell /usr/sbin/nologin bot00
```

```bash
git clone https://github.com/phillipzakas/bot00.git /opt/bot00 && cd /opt/bot00/server && npm ci --omit=dev && mkdir -p data
```

```bash
cp .env.example .env && chmod 600 .env && nano .env
```

In `.env`, fill in:

- `ACCESS_KEY`: the key you type once on each phone. Make one with `openssl rand -hex 16`.
- `RELAY_KEY`: the key each robot carries. Make another with `openssl rand -hex 16`.
- `LLM_API_KEY`: your OpenRouter key. Or set `LLM_BASE_URL` to your own model server.
- `MODEL_FAST`, `MODEL_ACTIVE`, `MODEL_DREAM`, `MODEL_FALLBACK`: the models the robot thinks with.
- Optional: `GROQ_API_KEY` (or `DEEPINFRA_API_KEY`, or `WHISPER_URL`) so it can hear you.

Then let the service read it:

```bash
chown -R bot00:bot00 /opt/bot00
```

## 5. Start it

```bash
cp /opt/bot00/deploy/bot00.service /etc/systemd/system/ && systemctl daemon-reload && systemctl enable --now bot00
```

```bash
cp /opt/bot00/deploy/Caddyfile /etc/caddy/Caddyfile && systemctl reload caddy
```

Check it. This should print `{"ok":true,...}`:

```bash
curl -s https://bot.container23.com/healthz
```

Logs, if something's off:

```bash
journalctl -u bot00 -f
```

## 6. Open it on your phone

Go to **https://bot.container23.com**, type your `ACCESS_KEY` once, and the app opens. The phone remembers the key for a year.

## 7. Flash the robot

Easiest: `firmware/install-chip.sh` on a Mac or Linux computer with the Pico on USB. With no arguments it sets up the direct link (the phone drives the chip over your Wi-Fi, with no server in between; it also makes the trust profile the phone needs). With `--relay root@your-server` it sets up the relay kind and reads the key from the server. See [firmware/README.md](firmware/README.md).

The installer at bot.container23.com/build sets up firmware that talks to *their* relay, so do not use it. By hand, for the relay kind, in `firmware/secrets.py`:

```python
WIFI_SSID = "your-wifi"
WIFI_PASSWORD = "your-wifi-password"
RELAY_HOST = "bot.container23.com"
RELAY_KEY = "the RELAY_KEY from the server's .env"
```

Then copy the files with `mpremote` as in the firmware README. The chip prints `PAIRING CODE: gb-xxxxxx`. Enter that code in the app.

## Updating

When bot00 changes on GitHub:

```bash
cd /opt/bot00 && sudo -u bot00 git pull && cd server && sudo -u bot00 npm ci --omit=dev && systemctl restart bot00
```

Run `npm test` in `server/` on your own computer to check the server and relay before you deploy.

## What works, and what doesn't yet

Works:

- The app.
- The brain, using your models and your key.
- The robot relay: walk, gestures, spin, and the robot's awake/asleep status.
- Ears (speech-to-text), once you set a key.
- Your own OpenRouter key per phone. The app's "bring your own key" option still works.
- Running the brain on your own computer, with the app's "DIY: your own server" option.
- The robot's own voice (meSpeak), voice detection (Silero) and face tracking (MediaPipe). Their files are in `app/`, with sources and licences in [app/vendor/README.md](app/vendor/README.md).

Not yet:

- **Fish.audio voices.** Answers "not available".
- **Credits, redeem codes, moving a creature between phones, the community gait gallery, "watch" links.** These were the original project's hosted services. On your server every phone you let in simply uses your key.

## Notes

- **Keep `.env` private.** It holds your keys and isn't in git.
- **Your keys are only as safe as `ACCESS_KEY`.** Anyone who has it can spend your model credits, so share it carefully.
- **The chip doesn't check the server's certificate.** MicroPython doesn't. Its link is still encrypted, and `RELAY_KEY` keeps other robots out.
- **Licence and name.** The code is PolyForm Noncommercial: fine to run and change for yourself, not to sell. The original project's name and logo are its author's trademarks. bot00 uses its own name and logo.
