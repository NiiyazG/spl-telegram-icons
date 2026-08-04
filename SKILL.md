---
name: telegram-sticker-publisher
description: Publish custom Telegram sticker packs and custom emoji packs from any set of images — validates assets, builds manifests, and publishes via Telegram Bot API
version: 1.1.0
author: Niyaz Garipov
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [Telegram, Stickers, Custom-Emoji, Publishing, Automation]
    category: productivity
    requires_toolsets: [terminal]
---

# Telegram Sticker & Emoji Publisher

Publish **any** set of images as a Telegram sticker pack, a custom emoji pack, or
both, through the Telegram Bot API. The skill is intentionally safe-by-default:
validation is read-only, publishing requires an explicit `--yes`, existing packs
are skipped, and bot tokens must never be printed.

The repository ships a bundled SPL-branded example under `assets/`; the same
tooling works with your own images and manifest.

## When to Use

Load this skill when the user asks to:

- create, publish, upload, or update a Telegram sticker pack or custom emoji pack;
- prepare a sticker/emoji set from a folder of images;
- validate sticker/emoji assets before publication;
- obtain the final `t.me/addstickers/...` or `t.me/addemoji/...` links.

Do not load this skill for ordinary Telegram messaging, channel posting, or bot
gateway setup.

## Prerequisites

1. Python 3.10 or newer.
2. Dependencies from `requirements.txt` (`requests`, `Pillow`).
3. A Telegram bot created through BotFather.
4. The numeric Telegram user ID of the human owner of the pack.
5. The owner must open the bot and send `/start` before publication.
6. The token must be supplied through the environment variable
   `TELEGRAM_BOT_TOKEN`; never ask the user to paste it into a public group or
   echo it in output.

Use the same bot as the Hermes Telegram gateway only when the user explicitly
approves it. API calls for sticker publication can use that bot, but do not call
`getUpdates`, because that can interfere with the running gateway.

## Quick Reference

From the skill directory, validate the bundled example:

```bash
python -m pip install -r requirements.txt
python scripts/publish_packs.py --action validate --type both
```

Publish your own pack (folders + manifest anywhere on disk):

```bash
export TELEGRAM_BOT_TOKEN='set-locally-do-not-paste-in-chat'
export TELEGRAM_OWNER_USER_ID='123456789'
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

Windows PowerShell:

```powershell
$env:TELEGRAM_BOT_TOKEN = 'set-locally-do-not-paste-in-chat'
$env:TELEGRAM_OWNER_USER_ID = '123456789'
python scripts/publish_packs.py --action publish --type both --stickers-dir C:\path\to\stickers --emoji-dir C:\path\to\emoji --manifest C:\path\to\manifest.json --title 'My Pack' --short-name-base my_pack --yes
```

## Procedure

### 1. Locate the skill directory

Use the active Hermes skill path. It is normally:

- macOS/Linux: `~/.hermes/skills/telegram-sticker-publisher`
- Windows: `%USERPROFILE%\.hermes\skills\telegram-sticker-publisher`

Run all commands from that directory. Do not invent paths. Use the terminal to
confirm the current location and that `SKILL.md`, `assets/`, and `scripts/` exist.

### 2. Inspect the request

Determine what the user wants:

- `regular` — large Telegram stickers;
- `custom_emoji` — inline custom emoji (Telegram Premium);
- `both` — default.

Ask for or locate the source images. If the user only says "publish the SPL
pack", use the bundled example assets and defaults (title `SPL Official`,
base name `spl_official`). For any other pack, ask for the images and agree on a
title and short-name base.

### 3. Prepare assets and manifest

Two folders of images, one for each pack type (may be the same folder):

- stickers: PNG/WEBP, one side exactly 512 px, the other no larger than 512 px;
- custom emoji: PNG/WEBP, exactly 100×100 px;
- both require an alpha (transparency) channel.

A JSON manifest maps each file stem (filename without extension) to emoji and
keywords. See "Manifest Format" below. If the user has no manifest, build one
from the file list, asking the user which emoji to associate with each image
(or propose sensible defaults).

### 4. Validate before any write

```bash
python scripts/publish_packs.py --action validate --type both \
  --stickers-dir <dir> --emoji-dir <dir> --manifest <manifest>
```

The validator confirms:

- every manifest stem resolves to an existing PNG/WEBP file;
- regular images have one side exactly 512 px;
- custom emoji images are exactly 100×100 px;
- alpha transparency is present;
- 1–20 emoji and 0–20 keywords per item, total keyword length ≤ 64 chars;
- no duplicate stems.

Stop on any validation error. Do not publish a partial set unless the user
explicitly asks for a reduced manifest.

### 5. Collect credentials safely

Required values:

- `TELEGRAM_BOT_TOKEN` — from BotFather;
- `TELEGRAM_OWNER_USER_ID` — numeric human user ID.

Prefer one of these approaches, in order:

1. The user sets environment variables directly on the Hermes host.
2. If invoked from Telegram and Hermes exposes the sender's numeric ID in
   trusted message metadata, use that ID after confirming it with the user.
3. Ask the user to obtain their numeric ID using Telegram's own account export
   or a trusted ID helper bot.

Never save the token in `SKILL.md`, `manifest.json`, shell history, a report, or
source control. Never display the token. If the token appears in output, advise
immediate revocation through BotFather.

### 6. Confirm the irreversible action

Before publication, show a compact plan containing:

- bot username, without the token;
- owner user ID;
- pack type(s);
- title and generated short names (Telegram appends `_by_<bot_username>`);
- asset count per pack;
- existing-pack policy: skip.

Ask for confirmation if the user has not already clearly requested immediate
publication. The script still requires `--yes`.

### 7. Publish

Run the publisher with the requested type:

1. calls `getMe` to obtain the bot username;
2. creates Telegram-compliant short names ending in `_by_<bot_username>`;
3. checks whether each set already exists;
4. skips existing sets safely;
5. submits all assets through `createNewStickerSet`;
6. writes `telegram_publication_report.json`;
7. prints the final installation links.

Do not use `--existing fail` unless the user wants strict CI behavior.

### 8. Verify

After creation:

1. inspect the report and confirm each status is `created` or `already_exists`;
2. open or fetch the resulting public link if a web tool is available;
3. confirm the pack title, type, and item count;
4. return both links to the user:
   - regular: `https://t.me/addstickers/<name>`
   - custom emoji: `https://t.me/addemoji/<name>`

Custom emoji may require Telegram Premium for users to add and use arbitrary
custom emoji sets. Regular sticker packs do not have that requirement.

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

- `stem` — image filename without extension; the file `{stem}.png` or
  `{stem}.webp` must exist in the corresponding directory.
- `emoji` — 1–20 emoji used by Telegram as the sticker reaction/association.
- `keywords` — optional, 0–20 search keywords, total length ≤ 64 chars.
- `kind` — optional: `regular`, `custom_emoji`, or `both` (default `both`).
  Use it when the sticker and emoji sets differ.

An item without `kind` must exist in both directories (the bundled SPL example
works this way).

## Bundled Example (SPL)

`assets/` contains 24 stickers (512 px) and 24 custom emoji (100×100 px) with
`assets/manifest.json`. Validate or publish them without any extra arguments:

```bash
python scripts/publish_packs.py --action validate --type both
python scripts/publish_packs.py --action publish --type both --title 'SPL Official' --short-name-base spl_official --yes
```

## Failure Handling

- `Unauthorized`: token is invalid or revoked. Ask the user to replace the
  environment variable; never request the token in chat.
- `Bad Request: USER_NOT_FOUND`: the owner ID is wrong or the user has not
  started the bot.
- `name is already occupied`: choose a different `--short-name-base` or use the
  existing set.
- `STICKER_PNG_*` or dimension errors: rerun validation and inspect the
  reported file.
- Timeout or transient 5xx: wait briefly and retry once. Do not blindly create a
  second pack under a new name.
- Existing pack: report its link and skip. The bundled script intentionally
  avoids duplicate appends.

## Security and Safety

- Treat the Telegram bot token as a secret.
- Do not commit `.env` files or publication reports containing private identifiers.
- Never delete or replace a live sticker set without a separate explicit user request.
- Never publish under a bot or owner identity that the user has not authorized.
- Avoid automated `getUpdates` calls when Hermes is already connected to Telegram.

## References

Read `references/telegram-api.md` for current API requirements and official links.
