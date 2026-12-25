#!/usr/bin/env python3
"""The front page and the wall come from kit/ now (a copy of brand.333.eco/demo/); this name keeps the old command working.
Site words, colors and groups: demo.json. After a board that is a cover changes: node kit/shots.mjs"""
import os, subprocess, sys
sys.exit(subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit", "build.py")]).returncode)
