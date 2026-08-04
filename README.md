# Telegram Sticker & Emoji Publisher

Publish **any** set of images as Telegram sticker packs and custom emoji packs
via the Telegram Bot API. Bundled example: 24 SPL-branded stickers + 24 custom
emoji, ready to use out of the box.

## What's Inside

- **Python publisher** (`scripts/publish_packs.py`) — validates assets and
  publishes packs via Telegram Bot API
- **Generic asset pipeline** — point `--stickers-dir` / `--emoji-dir` at any
  folders, provide a manifest, done
- **Bundled SPL example** — 24 stickers (512px PNG with alpha) + 24 custom
  emoji (100×100px PNG) under `assets/`

## Quick Start (bundled example)

```bash
pip install -r requirements.txt
python scripts/publish_packs.py --action validate --type both
```

## Publish Your Own Pack

1. Create a bot via [@BotFather](https://t.me/BotFather)
2. Prepare two folders (may be the same):
   - stickers: PNG/WEBP, one side exactly 512 px, with alpha
   - custom emoji: PNG/WEBP, exactly 100×100 px, with alpha
3. Write a manifest (see [Manifest Format](#manifest-format))
4. Set environment variables:

```bash
export TELEGRAM_BOT_TOKEN='your-bot-token'
export TELEGRAM_OWNER_USER_ID='123456789'
```

5. Validate, then publish:

```bash
python scripts/publish_packs.py \
  --action validate \
  --type both \
  --stickers-dir /path/to/stickers \
  --emoji-dir /path/to/emoji \
  --manifest /path/to/manifest.json

python scripts/publish_packs.py \
  --action publish \
  --type both \
  --stickers-dir /path/to/stickers \
  --emoji-dir /path/to/emoji \
  --manifest /path/to/manifest.json \
  --title 'My Pack' \
  --short-name-base my_pack \
  --yes
```

The script prints `t.me/addstickers/<name>` and `t.me/addemoji/<name>` links and
writes `telegram_publication_report.json`.

## Manifest Format

```json
{
  "version": 1,
  "items": [
    {"stem": "round_red", "emoji": ["🔴"], "keywords": ["red", "circle"], "kind": "regular"},
    {"stem": "square_green", "emoji": ["🟢"], "keywords": ["green", "square"], "kind": "custom_emoji"},
    {"stem": "star_boost", "emoji": ["⭐"], "keywords": ["star", "boost"], "kind": "both"}
  ]
}
```

- `stem` — image filename without extension (`{stem}.png` / `{stem}.webp`).
- `emoji` — 1–20 emoji associated with the sticker.
- `keywords` — optional search keywords (0–20, total ≤ 64 chars).
- `kind` — optional: `regular`, `custom_emoji`, or `both` (default `both`).

See `examples/manifest.example.json` for a template.

## Bundled SPL Example Assets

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

This repository is also a [Hermes Agent](https://hermes-agent.nousresearch.com)
skill. Copy the entire folder into your Hermes skills directory to use it:

- **Windows**: `%APPDATA%\hermes\skills\community\telegram-sticker-publisher\`
- **macOS/Linux**: `~/.hermes/skills/community/telegram-sticker-publisher/`

Or run `bash install.sh` / `install.ps1` from the repository root.

## License

MIT
