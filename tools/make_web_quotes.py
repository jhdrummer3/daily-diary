# SPDX-License-Identifier: AGPL-3.0-or-later
# Keeper Keyring. Copyright (C) 2026 Carol and Josh (jhdrummer3).
"""Writes www/quotes.js: the quotes in the order the Linux version uses, so a day has the same quote everywhere."""
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import diary_core as core  # noqa: E402
rows = [core.QUOTES[i] for i in core._order]
with open(os.path.join(HERE, "..", "www", "quotes.js"), "w", encoding="utf-8") as f:
    f.write("// Made by tools/make_web_quotes.py from data/quotes.json. Do not edit.\nvar QUOTES = [\n"
            + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n];\nif (typeof module !== 'undefined') module.exports = QUOTES;\n")
