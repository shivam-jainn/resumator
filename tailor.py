#!/usr/bin/env python3
import sys
from pathlib import Path

from resume_pipeline import tailor


def main():
    if len(sys.argv) < 2:
        print("Usage: python tailor.py jd.txt [output_name]")
        raise SystemExit(1)

    jd_input = sys.argv[1]
    output_name = sys.argv[2] if len(sys.argv) > 2 else "tailored"
    jd_text = Path(jd_input).read_text(encoding="utf-8")
    print(tailor(jd_text, output_name))


if __name__ == "__main__":
    main()
