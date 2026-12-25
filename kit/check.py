#!/usr/bin/env python3
"""In a demo repo:   python3 kit/check.py     Is kit/ exactly what its lock says? (A hand edit here would be lost at the next sync.)"""
import hashlib, json, pathlib, sys
K = pathlib.Path(__file__).resolve().parent; lock = json.loads((K / "kit.lock").read_text())
bad = [f for f, h in lock["files"].items() if not (K / f).exists() or hashlib.sha256((K / f).read_bytes()).hexdigest() != h]
sys.exit("kit/ was edited here: %s. Change brand.333.eco/demo/ and sync." % ", ".join(bad)) if bad else print("kit v%s: untouched" % lock["version"])
