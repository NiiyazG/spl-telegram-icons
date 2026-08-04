#!/usr/bin/env python3
"""Validate and publish Telegram sticker/custom-emoji packs through Bot API.

Works with any set of images: point --stickers-dir / --emoji-dir at your
folders and provide a manifest mapping each file stem to emoji and keywords.
The repository ships an SPL-branded example under assets/.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import requests
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    print(
        "Missing dependency. Run: python -m pip install -r requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(2) from exc

API_ROOT = "https://api.telegram.org"
VALID_SUFFIXES = {".png", ".webp"}


class TelegramAPIError(RuntimeError):
    def __init__(self, method: str, status: int, payload: dict[str, Any] | None):
        self.method = method
        self.status = status
        self.payload = payload or {}
        description = self.payload.get("description", "Unknown Telegram API error")
        super().__init__(f"{method}: HTTP {status}: {description}")


@dataclass(frozen=True)
class Asset:
    stem: str
    path: Path
    emoji: list[str]
    keywords: list[str]


class TelegramBotAPI:
    def __init__(self, token: str, timeout: int = 90):
        if not token or ":" not in token:
            raise ValueError("TELEGRAM_BOT_TOKEN looks invalid")
        self._base = f"{API_ROOT}/bot{token}"
        self._timeout = timeout
        self._session = requests.Session()

    def call(
        self,
        method: str,
        *,
        data: dict[str, Any] | None = None,
        files: dict[str, tuple[str, Any, str]] | None = None,
        allow_not_found: bool = False,
    ) -> Any:
        response = self._session.post(
            f"{self._base}/{method}",
            data=data or {},
            files=files,
            timeout=self._timeout,
        )
        try:
            payload = response.json()
        except ValueError as exc:
            raise TelegramAPIError(method, response.status_code, None) from exc

        if not response.ok or not payload.get("ok"):
            description = str(payload.get("description", "")).lower()
            if allow_not_found and response.status_code == 400 and (
                "stickerset_invalid" in description
                or "sticker set name is invalid" in description
            ):
                return None
            raise TelegramAPIError(method, response.status_code, payload)
        return payload.get("result")

    def get_me(self) -> dict[str, Any]:
        return self.call("getMe")

    def get_sticker_set(self, name: str) -> dict[str, Any] | None:
        return self.call("getStickerSet", data={"name": name}, allow_not_found=True)

    def create_set(
        self,
        *,
        owner_user_id: int,
        name: str,
        title: str,
        sticker_type: str,
        assets: list[Asset],
    ) -> bool:
        input_stickers: list[dict[str, Any]] = []
        file_fields: dict[str, tuple[str, Any, str]] = {}
        opened = []
        try:
            for index, asset in enumerate(assets, start=1):
                attach_name = f"sticker_{index:03d}"
                handle = asset.path.open("rb")
                opened.append(handle)
                file_fields[attach_name] = (
                    asset.path.name,
                    handle,
                    "image/png" if asset.path.suffix.lower() == ".png" else "image/webp",
                )
                input_stickers.append(
                    {
                        "sticker": f"attach://{attach_name}",
                        "format": "static",
                        "emoji_list": asset.emoji,
                        "keywords": asset.keywords,
                    }
                )

            result = self.call(
                "createNewStickerSet",
                data={
                    "user_id": str(owner_user_id),
                    "name": name,
                    "title": title,
                    "stickers": json.dumps(input_stickers, ensure_ascii=False),
                    "sticker_type": sticker_type,
                },
                files=file_fields,
            )
            return bool(result)
        finally:
            for handle in opened:
                handle.close()


def load_manifest(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read manifest {path}: {exc}") from exc
    if not isinstance(data.get("items"), list) or not data["items"]:
        raise SystemExit("Manifest must contain a non-empty 'items' list")
    return data


def build_assets(directory: Path, manifest: dict[str, Any], kind: str) -> list[Asset]:
    assets: list[Asset] = []
    errors: list[str] = []

    for item in manifest["items"]:
        item_kind = str(item.get("kind", "both")).strip()
        if item_kind not in ("both", "regular", "custom_emoji"):
            errors.append(f"{item.get('stem', '?')}: kind must be both/regular/custom_emoji")
            continue
        if item_kind != "both" and item_kind != kind:
            continue
        stem = str(item.get("stem", "")).strip()
        candidates = [directory / f"{stem}.png", directory / f"{stem}.webp"]
        path = next((candidate for candidate in candidates if candidate.exists()), None)
        if path is None:
            errors.append(f"Missing file for {stem} in {directory}")
            continue
        emoji = item.get("emoji") or []
        keywords = item.get("keywords") or []
        if not isinstance(emoji, list) or not (1 <= len(emoji) <= 20):
            errors.append(f"{stem}: emoji must contain 1-20 entries")
        if not isinstance(keywords, list) or len(keywords) > 20:
            errors.append(f"{stem}: keywords must contain 0-20 entries")
        if len("".join(map(str, keywords))) > 64:
            errors.append(f"{stem}: total keyword length must be <=64 characters")
        assets.append(
            Asset(
                stem=stem,
                path=path,
                emoji=[str(value) for value in emoji],
                keywords=[str(value) for value in keywords],
            )
        )

    if errors:
        raise SystemExit("Asset manifest errors:\n- " + "\n- ".join(errors))
    return assets


def validate_assets(assets: list[Asset], kind: str) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for asset in assets:
        if asset.stem in seen:
            errors.append(f"Duplicate manifest stem: {asset.stem}")
        seen.add(asset.stem)
        if asset.path.suffix.lower() not in VALID_SUFFIXES:
            errors.append(f"{asset.path.name}: only PNG/WEBP is supported")
            continue
        try:
            with Image.open(asset.path) as image:
                width, height = image.size
                has_alpha = image.mode in {"RGBA", "LA"} or "transparency" in image.info
                if kind == "regular" and not (
                    (width == 512 and height <= 512) or (height == 512 and width <= 512)
                ):
                    errors.append(
                        f"{asset.path.name}: regular sticker must have one side 512px; got {width}x{height}"
                    )
                if kind == "custom_emoji" and (width, height) != (100, 100):
                    errors.append(
                        f"{asset.path.name}: custom emoji must be 100x100px; got {width}x{height}"
                    )
                if not has_alpha:
                    errors.append(f"{asset.path.name}: transparent alpha channel is missing")
        except OSError as exc:
            errors.append(f"{asset.path.name}: invalid image: {exc}")
    return errors


def sanitize_component(value: str, fallback: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9_]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    if not value:
        value = fallback
    if not value[0].isalpha():
        value = f"s_{value}"
    return value


def pack_name(base: str, kind: str, bot_username: str) -> str:
    username = sanitize_component(bot_username.lstrip("@"), "telegram_bot")
    kind_part = "stickers" if kind == "regular" else "emoji"
    suffix = f"_{kind_part}_by_{username}"
    clean_base = sanitize_component(base, "pack")
    max_base = 64 - len(suffix)
    if max_base < 1:
        raise SystemExit("Bot username is too long to form a valid sticker-set name")
    clean_base = clean_base[:max_base].rstrip("_") or "s"
    name = re.sub(r"_+", "_", f"{clean_base}{suffix}")
    if len(name) > 64:
        raise AssertionError("pack name overflow")
    return name


def title_for(base_title: str, kind: str) -> str:
    suffix = " — стикеры" if kind == "regular" else " — эмодзи"
    title = (base_title.strip() or "My Pack") + suffix
    return title[:64].rstrip()


def parse_args() -> argparse.Namespace:
    default_root = Path(__file__).resolve().parents[1] / "assets"
    parser = argparse.ArgumentParser(
        description="Validate and publish Telegram sticker and custom emoji packs."
    )
    parser.add_argument(
        "--action",
        choices=["validate", "publish"],
        default="validate",
        help="validate performs no network writes; publish creates the selected pack(s)",
    )
    parser.add_argument(
        "--type",
        choices=["regular", "custom_emoji", "both"],
        default="both",
    )
    parser.add_argument("--assets-root", type=Path, default=default_root)
    parser.add_argument(
        "--stickers-dir",
        type=Path,
        default=None,
        help="Folder with regular sticker images (default: <assets-root>/stickers_512)",
    )
    parser.add_argument(
        "--emoji-dir",
        type=Path,
        default=None,
        help="Folder with custom emoji images (default: <assets-root>/emoji_100)",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="JSON manifest mapping file stems to emoji/keywords (default: <assets-root>/manifest.json)",
    )
    parser.add_argument("--owner-user-id", type=int, default=None)
    parser.add_argument("--bot-token", default=None, help=argparse.SUPPRESS)
    parser.add_argument(
        "--bot-username",
        default=None,
        help="Used for offline preview; publish obtains the username from getMe",
    )
    parser.add_argument("--short-name-base", default="my_pack")
    parser.add_argument("--title", default="My Pack")
    parser.add_argument(
        "--existing",
        choices=["skip", "fail"],
        default="skip",
        help="Safe behavior when the pack already exists",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Required for publish to confirm the irreversible API write",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("telegram_publication_report.json"),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    manifest_path = args.manifest or args.assets_root / "manifest.json"
    manifest = load_manifest(manifest_path)
    dirs = {
        "regular": args.stickers_dir or args.assets_root / "stickers_512",
        "custom_emoji": args.emoji_dir or args.assets_root / "emoji_100",
    }
    kinds = ["regular", "custom_emoji"] if args.type == "both" else [args.type]

    assets_by_kind: dict[str, list[Asset]] = {}
    all_errors: list[str] = []
    for kind in kinds:
        assets = build_assets(dirs[kind], manifest, kind)
        assets_by_kind[kind] = assets
        all_errors.extend(validate_assets(assets, kind))

    if all_errors:
        print("Validation failed:", file=sys.stderr)
        for error in all_errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    offline_username = args.bot_username or "your_bot"
    print(f"Validated {sum(map(len, assets_by_kind.values()))} files successfully.")
    for kind in kinds:
        print(
            f"Preview {kind}: {pack_name(args.short_name_base, kind, offline_username)} "
            f"({title_for(args.title, kind)})"
        )

    if args.action == "validate":
        print("No Telegram API write was performed.")
        return 0

    if not args.yes:
        print("Refusing to publish without --yes. Run validation first.", file=sys.stderr)
        return 2

    token = args.bot_token or os.environ.get("TELEGRAM_BOT_TOKEN")
    owner_user_id = args.owner_user_id or _int_env("TELEGRAM_OWNER_USER_ID")
    if not token:
        print("Set TELEGRAM_BOT_TOKEN in the environment.", file=sys.stderr)
        return 2
    if not owner_user_id:
        print("Set TELEGRAM_OWNER_USER_ID or pass --owner-user-id.", file=sys.stderr)
        return 2

    api = TelegramBotAPI(token)
    me = api.get_me()
    bot_username = me.get("username")
    if not bot_username:
        print("Telegram getMe did not return a bot username.", file=sys.stderr)
        return 2

    report: dict[str, Any] = {
        "ok": True,
        "bot_username": bot_username,
        "owner_user_id": owner_user_id,
        "packs": [],
    }

    for kind in kinds:
        name = pack_name(args.short_name_base, kind, bot_username)
        title = title_for(args.title, kind)
        existing = api.get_sticker_set(name)
        if existing is not None:
            if args.existing == "fail":
                raise SystemExit(f"Pack already exists: {name}")
            status = "already_exists"
        else:
            api.create_set(
                owner_user_id=owner_user_id,
                name=name,
                title=title,
                sticker_type=kind,
                assets=assets_by_kind[kind],
            )
            status = "created"

        link_prefix = "addstickers" if kind == "regular" else "addemoji"
        link = f"https://t.me/{link_prefix}/{name}"
        print(f"{status}: {link}")
        report["packs"].append(
            {
                "type": kind,
                "name": name,
                "title": title,
                "status": status,
                "link": link,
                "asset_count": len(assets_by_kind[kind]),
            }
        )

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Report written to {args.report}")
    return 0


def _int_env(name: str) -> int | None:
    value = os.environ.get(name)
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        raise SystemExit(f"{name} must be an integer")


if __name__ == "__main__":
    raise SystemExit(main())
