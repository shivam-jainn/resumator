import json
import os

from cache_store import build_bullet_cache, cache_needs_rebuild


def main():
    if cache_needs_rebuild():
        print("changes detected")
        build_bullet_cache()
    else:
        print("cache up to date")


if __name__ == "__main__":
    main()
