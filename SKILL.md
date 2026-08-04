---
name: spl-telegram-icons
description: Publish SPL sticker and custom emoji packs to Telegram
version: 1.0.0
author: Niyaz Garipov
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [Telegram, Stickers, Custom-Emoji, SPL, Automation]
    category: productivity
    requires_toolsets: [terminal]
---

# SPL Telegram Icons

Publish the bundled SPL artwork as a Telegram sticker pack, a custom emoji pack, or both. Use the included Python publisher through the terminal. The skill is intentionally safe-by-default: validation is read-only, publishing requires an explicit `--yes`, existing packs are skipped, and bot tokens must never be printed.

## When to Use

Load this skill when the user asks to:

- install, publish, upload, or update the SPL icons in Telegram;
- create an SPL sticker pack or custom emoji pack;
- validate the SPL Telegram assets before publication;
- obtain the final `t.me/addstickers/...` or `t.me/addemoji/...` links.

Do not load this skill for ordinary Telegram messaging, channel posting, or bot gateway setup.

## Prerequisites

1. Python 3.10 or newer.
2. Dependencies from `requirements.txt`.
3. A Telegram bot created through BotFather.
4. The numeric Telegram user ID of the human owner of the pack.
5. The owner must open the bot and send `/start` before publication.
6. The token must be supplied through the environment variable `TELEGRAM_BOT_TOKEN`; never ask the user to paste it into a public group or echo it in output.

Use the same bot as the Hermes Telegram gateway only when the user explicitly approves it. API calls for sticker publication can use that bot, but do not call `getUpdates`, because that can interfere with the running gateway.

## Quick Reference

From the skill directory:

```bash
python -m pip install -r requirements.txt
python scripts/publish_spl_packs.py --action validate --type both
```

Publish both packs:

```bash
export TELEGRAM_BOT_TOKEN='set-locally-do-not-paste-in-chat'
export TELEGRAM_OWNER_USER_ID='123456789'
python scripts/publish_spl_packs.py \
  --action publish \
  --type both \
  --title 'SPL Official' \
  --short-name-base spl_official \
  --yes
```

Windows PowerShell:

```powershell
$env:TELEGRAM_BOT_TOKEN = 'set-locally-do-not-paste-in-chat'
$env:TELEGRAM_OWNER_USER_ID = '123456789'
python scripts/publish_spl_packs.py --action publish --type both --title 'SPL Official' --short-name-base spl_official --yes
```

## Procedure

### 1. Locate the skill directory

Use the active Hermes skill path. It is normally:

- macOS/Linux: `~/.hermes/skills/spl-telegram-icons`
- Windows: `%USERPROFILE%\.hermes\skills\spl-telegram-icons`

Run all commands from that directory. Do not invent paths. Use the terminal to confirm the current location and that `SKILL.md`, `assets/`, and `scripts/` exist.

### 2. Inspect the request

Determine whether the user wants:

- `regular` — large Telegram stickers;
- `custom_emoji` — inline custom emoji;
- `both` — default.

Use the default title `SPL Official` and base name `spl_official` unless the user provides alternatives. Explain that Telegram automatically appends the publishing bot username to the short name.

### 3. Validate before any write

Install dependencies if missing, then run:

```bash
python scripts/publish_spl_packs.py --action validate --type both
```

The validator must confirm:

- 24 regular images with one side exactly 512 px;
- 24 custom emoji images exactly 100×100 px;
- PNG/WEBP format;
- alpha transparency;
- a valid emoji mapping for every item.

Stop on any validation error. Do not publish a partial set unless the user explicitly asks for a reduced manifest.

### 4. Collect credentials safely

Required values:

- `TELEGRAM_BOT_TOKEN` — from BotFather;
- `TELEGRAM_OWNER_USER_ID` — numeric human user ID.

Prefer one of these approaches, in order:

1. The user sets environment variables directly on the Hermes host.
2. If invoked from Telegram and Hermes exposes the sender's numeric ID in trusted message metadata, use that ID after confirming it with the user.
3. Ask the user to obtain their numeric ID using Telegram's own account export or a trusted ID helper bot.

Never save the token in `SKILL.md`, `manifest.json`, shell history, a report, or source control. Never display the token. If the token appears in output, advise immediate revocation through BotFather.

### 5. Confirm the irreversible action

Before publication, show a compact plan containing:

- bot username, without the token;
- owner user ID;
- pack type(s);
- title and generated short names;
- 24 assets per pack;
- existing-pack policy: skip.

Ask for confirmation if the user has not already clearly requested immediate publication. The script still requires `--yes`.

### 6. Publish

Run the publisher with the requested type. The script:

1. calls `getMe` to obtain the bot username;
2. creates Telegram-compliant short names ending in `_by_<bot_username>`;
3. checks whether each set already exists;
4. skips existing sets safely;
5. submits all 24 assets through `createNewStickerSet`;
6. writes `spl_telegram_publication_report.json`;
7. prints the final installation links.

Do not use `--existing fail` unless the user wants strict CI behavior.

### 7. Verify

After creation:

1. call the script result/report and confirm each status is `created` or `already_exists`;
2. open or fetch the resulting public link if a web tool is available;
3. confirm the pack title, type, and item count;
4. return both links to the user:
   - regular: `https://t.me/addstickers/<name>`
   - custom emoji: `https://t.me/addemoji/<name>`

Custom emoji may require Telegram Premium for users to add and use arbitrary custom emoji sets. Regular sticker packs do not have that requirement.

## Asset Map

The bundled `assets/manifest.json` maps the 24 SPL files to base emoji and search keywords. Do not reorder or rename assets unless the manifest is updated at the same time.

- `assets/stickers_512/` — regular sticker source images.
- `assets/emoji_100/` — custom emoji source images.
- `assets/manifest.json` — ordering, emoji associations, keywords.

## Failure Handling

- `Unauthorized`: token is invalid or revoked. Ask the user to replace the environment variable; never request the token in chat.
- `Bad Request: USER_NOT_FOUND`: the owner ID is wrong or the user has not started the bot.
- `name is already occupied`: choose a different `--short-name-base` or use the existing set.
- `STICKER_PNG_*` or dimension errors: rerun validation and inspect the reported file.
- Timeout or transient 5xx: wait briefly and retry once. Do not blindly create a second pack under a new name.
- Existing pack: report its link and skip. The bundled script intentionally avoids duplicate appends.

## Security and Safety

- Treat the Telegram bot token as a secret.
- Do not commit `.env` files or publication reports containing private identifiers.
- Never delete or replace a live sticker set without a separate explicit user request.
- Never publish under a bot or owner identity that the user has not authorized.
- Avoid automated `getUpdates` calls when Hermes is already connected to Telegram.

## References

Read `references/telegram-api.md` for current API requirements and official links.
