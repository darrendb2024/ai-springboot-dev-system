#!/usr/bin/env python3
"""Enable Langfuse: ensure config/.env exists and guide user to set API keys.
Run from repo root: python scripts/enable_langfuse.py
Optional: pass keys as env vars to set non-interactively:
  LANGFUSE_PUBLIC_KEY=pk-lf-xxx LANGFUSE_SECRET_KEY=sk-lf-xxx python scripts/enable_langfuse.py
"""
import os
import re
import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
config_dir = repo_root / "config"
env_file = config_dir / ".env"
env_example = config_dir / ".env.example"


def _check_already_ok():
    """Return True if Langfuse is already configured and reachable."""
    sys.path.insert(0, str(repo_root))
    from dotenv import load_dotenv
    if not env_file.exists():
        return False
    load_dotenv(env_file)
    pk = os.environ.get("LANGFUSE_PUBLIC_KEY")
    sk = os.environ.get("LANGFUSE_SECRET_KEY")
    if not pk or not sk or pk.startswith("pk-lf-your-") or sk.startswith("sk-lf-your-"):
        return False
    try:
        from langfuse import Langfuse
        base = os.environ.get("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
        client = Langfuse(public_key=pk, secret_key=sk, host=base)
        return bool(client.auth_check())
    except Exception:
        return False


def _ensure_env_file():
    if not env_file.exists() and env_example.exists():
        env_file.write_text(env_example.read_text(encoding="utf-8"), encoding="utf-8")
        print("Created config/.env from config/.env.example")
    if not env_file.exists():
        print("Error: config/.env not found and no .env.example to copy.")
        return False
    return True


def _set_env_var(key: str, value: str) -> bool:
    """Set or replace one variable in config/.env. Returns True if file was updated."""
    text = env_file.read_text(encoding="utf-8")
    # Match key=value line (value may contain =)
    pattern = re.compile(rf"^({re.escape(key)}\s*=\s*).*$", re.MULTILINE)
    new_line = f"{key}={value}\n"
    if pattern.search(text):
        new_text = pattern.sub(rf"\g<1>{value}", text)
    else:
        if "LANGFUSE_" not in text:
            new_text = text.rstrip() + "\n\n# Langfuse (enable tracing)\n" + new_line
        else:
            new_text = text.rstrip() + "\n" + new_line
    if new_text != text:
        env_file.write_text(new_text, encoding="utf-8")
        return True
    return False


def main():
    if _check_already_ok():
        print("Langfuse is already enabled and reachable.")
        return 0

    if not _ensure_env_file():
        return 1

    # Optional: set from environment (e.g. CI or user export)
    pk_from_env = os.environ.get("LANGFUSE_PUBLIC_KEY")
    sk_from_env = os.environ.get("LANGFUSE_SECRET_KEY")
    if pk_from_env and sk_from_env and not pk_from_env.startswith("pk-lf-your-") and not sk_from_env.startswith("sk-lf-your-"):
        _set_env_var("LANGFUSE_PUBLIC_KEY", pk_from_env)
        _set_env_var("LANGFUSE_SECRET_KEY", sk_from_env)
        _set_env_var("LANGFUSE_BASE_URL", os.environ.get("LANGFUSE_BASE_URL", "https://cloud.langfuse.com"))
        print("Updated config/.env with LANGFUSE_* from environment.")
        # Re-check
        if _check_already_ok():
            print("Langfuse: OK — reachable and authenticated.")
            return 0
        print("Keys set but auth_check failed. Check keys and network.")
        return 1

    # Interactive: prompt for keys
    print("To enable Langfuse, add your API keys to config/.env")
    print("1. Open: https://cloud.langfuse.com")
    print("2. Sign in → select or create a project → Settings → API Keys")
    print("3. Create/copy Public Key and Secret Key")
    print("4. Edit config/.env and set (replace placeholder values):")
    print("")
    print("   LANGFUSE_PUBLIC_KEY=pk-lf-xxxx")
    print("   LANGFUSE_SECRET_KEY=sk-lf-xxxx")
    print("   LANGFUSE_BASE_URL=https://cloud.langfuse.com")
    print("   ENABLE_TRACING=true")
    print("")
    try:
        pk = input("Paste LANGFUSE_PUBLIC_KEY (or Enter to skip): ").strip()
        sk = input("Paste LANGFUSE_SECRET_KEY (or Enter to skip): ").strip()
    except EOFError:
        pk = sk = ""
    if pk and sk:
        _set_env_var("LANGFUSE_PUBLIC_KEY", pk)
        _set_env_var("LANGFUSE_SECRET_KEY", sk)
        _set_env_var("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
        # Don't re-read .env into os.environ for auth_check (we have pk, sk in hand)
        try:
            from langfuse import Langfuse
            client = Langfuse(public_key=pk, secret_key=sk, host="https://cloud.langfuse.com")
            if client.auth_check():
                print("Langfuse: OK — enabled and reachable.")
                return 0
            print("Keys saved but auth_check failed. Check network.")
        except Exception as e:
            print(f"Keys saved. Check failed: {e}")
        return 1

    print("Skipped. After editing config/.env, run: python scripts/check_langfuse.py")
    return 1


if __name__ == "__main__":
    sys.exit(main())
