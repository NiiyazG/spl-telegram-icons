# Установка навыка SPL в Hermes

## Вариант 1 — вручную

Распакуйте папку `spl-telegram-icons` целиком в каталог навыков Hermes:

- macOS/Linux: `~/.hermes/skills/spl-telegram-icons`
- Windows: `%USERPROFILE%\.hermes\skills\spl-telegram-icons`

Перезапустите Hermes или обновите список навыков. Команда навыка:

```text
/spl-telegram-icons
```

## Вариант 2 — скрипт установки

macOS/Linux:

```bash
bash install.sh
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

## Первая проверка

```bash
cd ~/.hermes/skills/spl-telegram-icons
python -m pip install -r requirements.txt
python scripts/publish_spl_packs.py --action validate --type both
```

После проверки попросите Hermes:

```text
/spl-telegram-icons опубликуй оба набора SPL в Telegram. Сначала проверь файлы и покажи план без раскрытия токена.
```

Токен Telegram-бота задавайте только локально через переменную среды `TELEGRAM_BOT_TOKEN`. Числовой ID владельца задаётся в `TELEGRAM_OWNER_USER_ID`.
