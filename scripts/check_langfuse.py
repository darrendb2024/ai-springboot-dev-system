#!/usr/bin/env python3
"""Check if Langfuse is configured and reachable (auth_check).
Run from repo root: python scripts/check_langfuse.py
"""
import sys
from pathlib import Path

# Add repo root so we can import src
repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))

def main():
    # Minimal config load (no full logging)
    from dotenv import load_dotenv
    env_file = repo_root / "config" / ".env"
    if env_file.exists():
        load_dotenv(env_file)
    else:
        print("Langfuse: SKIP — config/.env not found")
        return 1

    pk = __import__("os").environ.get("LANGFUSE_PUBLIC_KEY")
    sk = __import__("os").environ.get("LANGFUSE_SECRET_KEY")
    base = __import__("os").environ.get("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")

    if not pk or not sk:
        print("Langfuse: DISABLED — LANGFUSE_PUBLIC_KEY or LANGFUSE_SECRET_KEY not set in config/.env")
        return 1
    if pk.startswith("pk-lf-your-") or sk.startswith("sk-lf-your-"):
        print("Langfuse: DISABLED — keys look like placeholders; set real keys from https://cloud.langfuse.com")
        return 1

    try:
        from langfuse import Langfuse
        client = Langfuse(public_key=pk, secret_key=sk, host=base)
        if client.auth_check():
            print("Langfuse: OK — reachable and authenticated (traces will be sent to Langfuse Cloud)")
            return 0
        else:
            print("Langfuse: AUTH FAILED — check keys and network; Langfuse Cloud may be unreachable")
            return 1
    except Exception as e:
        print(f"Langfuse: ERROR — {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
