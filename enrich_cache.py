import json

from cache_store import build_bullet_cache


def main():
    bullets = build_bullet_cache()
    print()
    print(f"Saved {len(bullets)} bullets to cache/bullets.json")


if __name__ == "__main__":
    main()
