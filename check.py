import os
import sys
import importlib
import urllib.request
import urllib.error
import json

REQUIRED_PACKAGES = [
    "telegram",   # python-telegram-bot (إن كنت تستخدمها)
    "dotenv",     # python-dotenv (اختياري)
]

REQUIRED_ENV_VARS = [
    "BOT_TOKEN",
]


def check_python_version() -> bool:
    major, minor = sys.version_info[:2]
    ok = (major, minor) >= (3, 9)
    status = "OK" if ok else "WARN"
    print(f"[{status}] Python version: {sys.version.split()[0]}")
    return ok


def check_packages() -> bool:
    all_ok = True
    for pkg in REQUIRED_PACKAGES:
        try:
            importlib.import_module(pkg)
            print(f"[OK] Package installed: {pkg}")
        except ImportError:
            print(f"[MISSING] Package not found: {pkg}")
            all_ok = False
    return all_ok


def check_env_vars() -> bool:
    all_ok = True
    for var in REQUIRED_ENV_VARS:
        val = os.getenv(var, "").strip()
        if val:
            print(f"[OK] Env var set: {var}")
        else:
            print(f"[MISSING] Env var not set: {var}")
            all_ok = False
    return all_ok


def check_telegram_token(token: str) -> bool:
    url = f"https://api.telegram.org/bot{token}/getMe"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("ok"):
                bot = data.get("result", {})
                print(
                    f"[OK] Telegram bot connected: @{bot.get('username')} "
                    f"(id={bot.get('id')})"
                )
                return True
            print(f"[FAIL] Telegram API returned ok=false: {data}")
            return False
    except urllib.error.HTTPError as e:
        print(f"[FAIL] Telegram HTTP error: {e.code}")
        return False
    except Exception as e:
        print(f"[FAIL] Connection error: {e}")
        return False


def main() -> int:
    print("=== Cinema_bot Environment Check ===")
    py_ok = check_python_version()
    pkg_ok = check_packages()
    env_ok = check_env_vars()

    token = os.getenv("BOT_TOKEN", "").strip()
    tg_ok = check_telegram_token(token) if token else False

    if py_ok and env_ok and tg_ok:
        print("\nResult: READY (core checks passed).")
        if not pkg_ok:
            print("Note: Some optional/listed packages were missing; verify requirements.txt.")
        return 0

    print("\nResult: NOT READY (fix the items above before running the bot).")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
