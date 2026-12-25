#!/usr/bin/env python3
"""Check the lists of launchers' games, and put them together as the one file Crumpet
Fetch reads.

    launchers.py launchers                    check launchers/*.json
    launchers.py launchers launchers.json     check, and write the one list

The rules are those Crumpet Fetch reads by (its `crates/fetch/src/launchers.rs`). It
passes by a whole launcher where one of its games breaks one, and keeps the list it had.
"""
import glob
import json
import os
import re
import sys

# The launchers Crumpet Fetch knows how to open. Another needs a release of it first.
KNOWN = {"battle-net", "ubisoft-connect", "ea-app", "rockstar-games"}
KINDS = {"action", "adventure", "arcade", "puzzle", "board", "rpg", "shooter", "strategy", "simulation",
         "racing", "sports", "kids"}
GAME = {"id", "name", "kind", "code", "steam", "mac", "free"}
LAUNCHER = {"format", "fetch", "id", "name", "maker", "games"}


def plain(text):
    return isinstance(text, str) and text.strip() and text.isprintable() and len(text.encode()) <= 100


def text(entry, field):
    """A field that may be left out. (Anything but text is wrong: no rule lets "?" pass.)"""
    said = entry.get(field, "")
    return said if isinstance(said, str) else "?"


def problems(entry, file_name):
    """What is wrong with one launcher's file, a line each."""
    if not isinstance(entry, dict) or not isinstance(entry.get("games", []), list):
        yield "it is not one launcher with a list of games"
        return
    part = r" *(>=|<=|>|<|=) *[0-9]{1,9}(\.[0-9]{1,9}){0,2} *"
    if "fetch" in entry and not re.fullmatch(rf"\*|{part}(,{part})*", text(entry, "fetch")):
        yield "\"fetch\" is not a range such as \">=0.12.0\""
    if type(entry.get("format")) is not int or entry["format"] != 1:
        yield "\"format\" is not 1"
    if text(entry, "id") not in KNOWN:
        yield f"\"{entry.get('id')}\" is not a launcher Crumpet Fetch knows"
    if f"{entry.get('id')}.json" != file_name:
        yield "the file is not named after its id"
    for word in sorted(entry.keys() - LAUNCHER):
        yield f"\"{word}\" is not a field"
    if not plain(entry.get("name")) or not plain(entry.get("maker")):
        yield "it needs a name and a maker"
    seen = set()
    for game in entry.get("games", []):
        if not isinstance(game, dict):
            yield f"{game}: it is not a game"
            continue
        called = text(game, "id")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,59}", called):
            yield f"{called}: an id is small letters, digits and hyphens"
        if called in seen:
            yield f"{called}: listed twice"
        seen.add(called)
        if not plain(game.get("name")):
            yield f"{called}: it needs a name"
        if text(game, "kind") not in KINDS:
            yield f"{called}: \"{game.get('kind')}\" is not a kind of game"
        if not re.fullmatch(r"[A-Za-z0-9_]{0,40}", text(game, "code")):
            yield f"{called}: a code is letters, digits and _"
        if not re.fullmatch(r"[0-9]{0,12}", text(game, "steam")):
            yield f"{called}: Steam's number is a number, in quotes"
        for word in ("mac", "free"):
            if not isinstance(game.get(word, False), bool):
                yield f"{called}: \"{word}\" is true or false, without quotes"
        for word in sorted(game.keys() - GAME):
            yield f"{called}: \"{word}\" is not a field"
    if not seen:
        yield "it has no games"


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.stdout.reconfigure(errors="backslashreplace")
    entries, wrong = [], 0
    for path in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
        try:
            with open(path, encoding="utf-8") as file:
                entry = json.load(file)
        except (ValueError, OSError, RecursionError) as error:
            print(f"{path}: not read: {error}")
            wrong += 1
            continue
        for problem in problems(entry, os.path.basename(path)):
            print(f"{path}: {problem}")
            wrong += 1
        entries.append(entry)
    if wrong or not entries:
        sys.exit(f"{wrong} things to put right" if wrong else "no lists there")
    if len(sys.argv) == 3:
        with open(sys.argv[2], "w", encoding="utf-8") as file:
            json.dump({"format": 2, "launchers": entries}, file, ensure_ascii=False, indent=1)
            file.write("\n")
    print(f"{sum(len(entry['games']) for entry in entries)} games of {len(entries)} launchers")


if __name__ == "__main__":
    main()
