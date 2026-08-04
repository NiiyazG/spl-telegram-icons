# SPL Telegram Icons

Publish SPL-branded sticker and custom emoji packs to Telegram via Bot API.

## What's Inside

- **24 stickers** — 512px PNG with alpha, ready for Telegram sticker packs
- **24 custom emojis** — 100×100px PNG, for Telegram Premium users
- **Python publisher** — validates assets and publishes via Telegram Bot API

## Quick Start

```bash
pip install -r requirements.txt
python scripts/publish_spl_packs.py --action validate --type both
```

## Publish to Telegram

1. Create a bot via [@BotFather](https://t.me/BotFather)
2. Set environment variables:

```bash
export TELEGRAM_BOT_TOKEN='your-bot-token'
export TELEGRAM_OWNER_USER_ID='123456789'
```

3. Publish both packs:

```bash
python scripts/publish_spl_packs.py \
  --action publish \
  --type both \
  --title 'SPL Team' \
  --short-name-base spl_team \
  --yes
```

## Assets

| # | File | Emoji |
|---|------|-------|
| 1 | 01_logo | ◼️ |
| 2 | 02_like | 👍 |
| 3 | 03_heart | ❤️ |
| 4 | 04_fire | 🔥 |
| 5 | 05_rocket | 🚀 |
| 6 | 06_smile | 😀 |
| 7 | 07_laugh | 😂 |
| 8 | 08_quality_100 | 💯 |
| 9 | 09_trophy | 🏆 |
| 10 | 10_diamond | 💎 |
| 11 | 11_shield | 🛡️ |
| 12 | 12_lock | 🔒 |
| 13 | 13_surprise | 😵 |
| 14 | 14_handshake | 🤝 |
| 15 | 15_money | 💰 |
| 16 | 16_idea | 💡 |
| 17 | 17_target | 🎯 |
| 18 | 18_megaphone | 📣 |
| 19 | 19_chat | 💬 |
| 20 | 20_search | 🔍 |
| 21 | 21_gear | ⚙️ |
| 22 | 22_growth | 📈 |
| 23 | 23_party | 🎉 |
| 24 | 24_cool_smile | 😎 |

## Hermes Skill

This repository is also a [Hermes Agent](https://hermes-agent.nousresearch.com) skill. Copy the entire folder into your Hermes skills directory to use it:

- **Windows**: `%APPDATA%\hermes\skills\community\spl-telegram-icons\`
- **macOS/Linux**: `~/.hermes/skills/community/spl-telegram-icons/`

## License

MIT
