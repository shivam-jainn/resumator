import json
import subprocess
import sys
from pathlib import Path

def main():
    if len(sys.argv) != 2:
        print("Usage: python auto_tailor.py jd.txt")
        raise SystemExit(1)

    jd_path = Path(sys.argv[1])
    if not jd_path.exists():
        raise SystemExit(f"File not found: {jd_path}")

    subprocess.run(["python", "app.py", "tailor", str(jd_path), "--output", "auto_generated"], check=True)
    subprocess.run(["python", "app.py", "gen", "variants/auto_generated.yml"], check=True)
    print("Generated:")
    print("variants/auto_generated.yml")
    print("generated/auto_generated.tex")


if __name__ == "__main__":
    main()
