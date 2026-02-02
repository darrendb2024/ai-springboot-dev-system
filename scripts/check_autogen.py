#!/usr/bin/env python3
"""Check if AutoGen discussions are enabled in config (same loading as app).
Run from repo root: python scripts/check_autogen.py

AutoGen runs only when:
  1. ENABLE_DISCUSSION=true in config/.env
  2. You do NOT pass --no-discussion when running python -m src.main
"""
import os
import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))
config_dir = repo_root / "config"
env_file = config_dir / ".env"


def main():
    if not env_file.exists():
        print("AutoGen: UNKNOWN — config/.env not found (create from config/.env.example)")
        return 1

    # Load config the same way as the app (ConfigManager -> Settings from .env)
    from src.utils.config import initialize_config, get_config
    initialize_config(config_dir)
    config = get_config()
    enable_discussion = config.get_agent_config().enable_discussion
    raw_env = os.environ.get("ENABLE_DISCUSSION", "(not set)")
    print(f"ENABLE_DISCUSSION from .env (raw): {repr(raw_env)}")
    print(f"Config enable_discussion (used by crew): {enable_discussion}")

    if not enable_discussion:
        print("")
        print("AutoGen: DISABLED (ENABLE_DISCUSSION is false or unset in config/.env)")
        print("  → Set ENABLE_DISCUSSION=true in config/.env (no spaces, lowercase 'true').")
        print("  → Restart the run after changing .env.")
        print("  → See docs/AUTOGEN_VERIFY.md for full criteria.")
        return 1

    # Try to create ArchitectureDebate (same as DevelopmentCrew) to catch init errors
    try:
        from src.autogen_groups.architecture_debate import ArchitectureDebate
        ArchitectureDebate()
        print("")
        print("AutoGen: ENABLED — Architecture Debate and Code Review Debate will run (unless --no-discussion)")
        print("  → When running a task, look for log: 'Running architecture debate...' and 'Running code review debate...'")
        print("  → If you still don't see debate: ensure you do NOT pass --no-discussion.")
        return 0
    except Exception as e:
        print("")
        print("AutoGen: ENABLED in config but initialization FAILED:")
        print(f"  {e}")
        print("  → Fix the error above (e.g. missing pyautogen, LLM key, or dependency).")
        return 1


if __name__ == "__main__":
    sys.exit(main())
