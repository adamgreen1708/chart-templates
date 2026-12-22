#!/usr/bin/env python3
"""Read-only, exact public EPL JSON comparison; no publication privileges."""
import argparse
import hashlib
import time
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://coffeetableviz.com/assets/data/epl-2627-unfolded.json"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--expected", type=Path, required=True)
    p.add_argument("--attempts", type=int, default=1)
    p.add_argument("--delay", type=int, default=30)
    args = p.parse_args()
    expected = args.expected.read_bytes()
    digest = hashlib.sha256(expected).hexdigest()
    for attempt in range(args.attempts):
        try:
            req = Request(f"{URL}?verify={digest[:16]}-{attempt}",
                          headers={"Cache-Control":"no-cache", "Accept":"application/json"})
            with urlopen(req, timeout=20) as res:
                actual = res.read(4000001)
            if actual == expected:
                print(f"Public EPL JSON SHA256 verified: {digest}")
                return
            print("Public EPL JSON does not yet match main", flush=True)
        except (OSError, ValueError, TimeoutError) as exc:
            print(f"Public EPL JSON unavailable: {exc}", flush=True)
        if attempt + 1 < args.attempts:
            time.sleep(args.delay)
    raise RuntimeError("Public EPL JSON verification exhausted")

if __name__ == "__main__":
    main()
