# Telegram API Reference

Official sources used by this skill:

- Static stickers and emoji requirements: https://core.telegram.org/stickers
- Telegram Bot API: https://core.telegram.org/bots/api
- Hermes skill system: https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
- Creating Hermes skills: https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills

Key constraints implemented by the validator and publisher:

- regular static stickers: PNG/WEBP, one side exactly 512 px and the other no larger than 512 px;
- static custom emoji: PNG/WEBP, exactly 100×100 px;
- `createNewStickerSet` accepts 1–50 initial stickers;
- Bot-created set names must end in `_by_<bot_username>`;
- `InputSticker` requires a static format and 1–20 associated emoji;
- regular and custom emoji packs use different public link prefixes.

Re-check the official documentation before modifying the publisher because Telegram may extend the Bot API.
