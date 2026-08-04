# Установка навыка Telegram Sticker & Emoji Publisher в Hermes

## Вариант 1 — вручную

Распакуйте папку `telegram-sticker-publisher` целиком в каталог навыков Hermes:

- macOS/Linux: `~/.hermes/skills/telegram-sticker-publisher`
- Windows: `%USERPROFILE%\.hermes\skills\telegram-sticker-publisher`

Перезапустите Hermes или обновите список навыков.

## Вариант 2 — скрипт установки

macOS/Linux:

```bash
bash install.sh
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

## Первая проверка (встроенный SPL-пример)

```bash
cd ~/.hermes/skills/telegram-sticker-publisher
python -m pip install -r requirements.txt
python scripts/publish_packs.py --action validate --type both
```

## Свои стикеры и эмодзи

1. Подготовьте две папки с изображениями: стикеры (одна сторона ровно 512 px,
   PNG/WEBP, прозрачность) и эмодзи (ровно 100×100 px, PNG/WEBP, прозрачность).
2. Создайте манифест — шаблон в `examples/manifest.example.json`.
3. Запустите валидацию и публикацию:

```bash
python scripts/publish_packs.py --action validate --type both \
  --stickers-dir /path/to/stickers \
  --emoji-dir /path/to/emoji \
  --manifest /path/to/manifest.json

python scripts/publish_packs.py --action publish --type both \
  --stickers-dir /path/to/stickers \
  --emoji-dir /path/to/emoji \
  --manifest /path/to/manifest.json \
  --title 'Мой набор' --short-name-base my_pack --yes
```

Токен Telegram-бота задавайте только локально через переменную среды
`TELEGRAM_BOT_TOKEN`. Числовой ID владельца задаётся в `TELEGRAM_OWNER_USER_ID`.
