#!/usr/bin/env python3
"""
Verify CrewAI and AutoGen installation.
Run from project root: python scripts/check_install.py
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_cmd(cmd: list, capture: bool = True) -> tuple[int, str]:
    r = subprocess.run(cmd, capture_output=capture, text=True, cwd=PROJECT_ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    return r.returncode, out.strip()


def check_pip_package(name: str) -> bool:
    code, _ = run_cmd([sys.executable, "-m", "pip", "show", name])
    return code == 0


def main():
    print("=" * 60)
    print("CrewAI & AutoGen installation check")
    print("=" * 60)

    # 1. CrewAI
    print("\n[1] CrewAI")
    if check_pip_package("crewai"):
        code, out = run_cmd([sys.executable, "-m", "pip", "show", "crewai"])
        for line in out.splitlines():
            if line.lower().startswith("version:"):
                print(f"    OK   crewai {line.split(':', 1)[1].strip()}")
                break
    else:
        print("    MISS crewai not installed")
        print("    Run: pip install 'crewai>=0.28.0'")

    try:
        import crewai
        print("    OK   import crewai")
    except Exception as e:
        print(f"    FAIL import crewai: {e}")

    # 2. crewai-tools
    print("\n[2] crewai-tools")
    if check_pip_package("crewai-tools"):
        code, out = run_cmd([sys.executable, "-m", "pip", "show", "crewai-tools"])
        for line in out.splitlines():
            if line.lower().startswith("version:"):
                print(f"    OK   crewai-tools {line.split(':', 1)[1].strip()}")
                break
    else:
        print("    MISS crewai-tools not installed")
        print("    Run: pip install 'crewai-tools>=0.4.0'")

    try:
        from crewai.tools import BaseTool
        print("    OK   from crewai.tools import BaseTool")
    except Exception as e:
        print(f"    FAIL crewai.tools.BaseTool: {e}")

    # 3. AutoGen (pyautogen)
    print("\n[3] AutoGen (pyautogen)")
    if check_pip_package("pyautogen"):
        code, out = run_cmd([sys.executable, "-m", "pip", "show", "pyautogen"])
        for line in out.splitlines():
            if line.lower().startswith("version:"):
                print(f"    OK   pyautogen {line.split(':', 1)[1].strip()}")
                break
    else:
        print("    MISS pyautogen not installed")
        print("    Run: pip install 'pyautogen>=0.2.0'")

    try:
        import autogen
        print("    OK   import autogen")
    except Exception as e:
        print(f"    FAIL import autogen: {e}")

    # 4. CrewAI CLI (optional)
    print("\n[4] CrewAI CLI (optional)")
    try:
        code, out = run_cmd([sys.executable, "-m", "crewai", "version"], capture=True)
        if code == 0:
            print("    OK   crewai version")
            for line in out.splitlines():
                if line.strip():
                    print(f"         {line.strip()}")
        else:
            code2, out2 = run_cmd(["crewai", "version"], capture=True)
            if code2 == 0:
                print("    OK   crewai (CLI) version")
            else:
                print("    SKIP crewai CLI not found (optional)")
    except FileNotFoundError:
        print("    SKIP crewai CLI not found (optional)")

    print("\n" + "=" * 60)
    print("Done. Fix any MISS/FAIL before running the AI dev system.")
    print("=" * 60)


if __name__ == "__main__":
    main()
