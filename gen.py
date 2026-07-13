#!/usr/bin/env python3
import sys

from resume_pipeline import build_resume


def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py variants/hft_trading.yml")
        raise SystemExit(1)
    print(build_resume(sys.argv[1]))


if __name__ == "__main__":
    main()
