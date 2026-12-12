#!/usr/bin/env python3
"""Flatten a saved DataForSEO YouTube subtitles result into plain text.

Usage: python3 flatten_transcript.py <saved-result-file> <out.txt>
"""
import json
import re
import sys


def collect(node, out):
    if isinstance(node, dict):
        text = node.get("text")
        if isinstance(text, str):
            out.append(text.replace("\n", " "))
        for value in node.values():
            collect(value, out)
    elif isinstance(node, list):
        for value in node:
            collect(value, out)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    raw = open(sys.argv[1], encoding="utf-8").read()
    data = json.loads(raw[raw.find("{"):] if not raw.lstrip().startswith(("{", "[")) else raw)
    # Results saved by the harness may wrap the payload as [{"type": "text", "text": "<json>"}].
    if isinstance(data, list) and data and isinstance(data[0], dict) and "text" in data[0]:
        try:
            data = json.loads(data[0]["text"])
        except (TypeError, ValueError):
            pass
    parts = []
    collect(data, parts)
    text = re.sub(r"\s+", " ", " ".join(parts)).strip()
    open(sys.argv[2], "w", encoding="utf-8").write(text + "\n")
    print(f"{len(text.split())} words -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
