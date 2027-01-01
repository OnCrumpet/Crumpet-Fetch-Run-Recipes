#!/usr/bin/env python3
"""Count what people have said of each run recipe, and put it beside the recipes
in the list Crumpet Fetch reads.

People say it from Crumpet Market: "It worked" or "It did not" on a program's page. Crumpet Market
files that under their own GitHub name as a comment on the recipe's issue here, in
lines this script reads:

    works: yes
    system: arch
    proton: standard

One person's latest word on a recipe is the one that counts. A comment in any other
form is a comment, and is not counted.

    records.py index.json            count, and write the records into index.json
    records.py index.json --open     also open an issue for each recipe that has none

It talks to GitHub through `gh`, as whoever `GH_TOKEN` is.
"""
import json
import os
import re
import subprocess
import sys

REPO = os.environ.get("GITHUB_REPOSITORY", "OnCrumpet/Crumpet-Fetch-Run-Recipes")
LABEL = "does-it-work"
TITLE = "Does it work? {}"
# The kinds of system Crumpet Fetch counts by. Anything else is not a vote.
SYSTEMS = {"arch", "debian", "fedora", "suse", "alpine", "crumpetos", "other"}
# Only issues this repository opened itself are counted from: anybody can open an
# issue with the right title.
OURS = {"github-actions[bot]", REPO.split("/")[0]}


def gh(*args, paginate=False):
    command = ["gh", "api", *(["--paginate", "--slurp"] if paginate else []), *args]
    out = subprocess.run(command, check=True, capture_output=True, text=True).stdout
    data = json.loads(out)
    if paginate:
        return [item for page in data for item in page]
    return data


def vote_in(body):
    """(works, system) said by a comment, or None where it says neither."""
    said = dict(re.findall(r"^(works|system): ([a-z]{1,12})\s*$", body or "", flags=re.M))
    if said.get("works") not in ("yes", "no") or said.get("system") not in SYSTEMS:
        return None
    return said["works"] == "yes", said["system"]


def tally(comments):
    """The record of one recipe from its issue's comments, oldest first."""
    latest = {}
    for comment in comments:
        vote = vote_in(comment.get("body"))
        who = (comment.get("user") or {}).get("login")
        # A bot's word is not a person's.
        if vote and who and (comment.get("user") or {}).get("type") == "User":
            latest[who] = (vote, comment.get("created_at", "")[:10])
    by_system, last = {}, ""
    for (works, system), day in latest.values():
        counts = by_system.setdefault(system, {"system": system, "works": 0, "fails": 0})
        counts["works" if works else "fails"] += 1
        if works:
            last = max(last, day)
    return {"last": last, "votes": [by_system[system] for system in sorted(by_system)]}


def main():
    path = sys.argv[1]
    may_open = "--open" in sys.argv[2:]
    index = json.load(open(path, encoding="utf-8"))
    issues = gh(f"repos/{REPO}/issues?labels={LABEL}&state=open&per_page=100", paginate=True)
    known = {
        issue["title"]: issue["number"]
        for issue in issues
        if (issue.get("user") or {}).get("login") in OURS and "pull_request" not in issue
    }
    records = {}
    for recipe in index.get("recipes", []):
        rid, name = recipe["id"], recipe.get("name", recipe["id"])
        title = TITLE.format(rid)
        number = known.get(title)
        if number is None and may_open:
            body = (
                f"What people say of the run recipe for **{name}** (`recipes/{rid}.json`).\n\n"
                "Crumpet Market asks whoever installed the program with this recipe whether it worked, and "
                "files the answer here for them. The answers are counted into the list Crumpet Fetch reads: "
                "a recipe that enough people on one kind of system say works is used there by default.\n\n"
                "To say more than yes or no, write a comment of your own: it is read by people, not counted."
            )
            made = gh(f"repos/{REPO}/issues", "-f", f"title={title}", "-f", f"body={body}", "-f", f"labels[]={LABEL}")
            number = made["number"]
        if number is None:
            continue
        comments = gh(f"repos/{REPO}/issues/{number}/comments?per_page=100", paginate=True)
        records[rid] = {"issue": number, **{k: v for k, v in tally(comments).items() if v}}
    if records:
        index["records"] = records
    json.dump(index, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"{len(records)} of {len(index.get('recipes', []))} recipes have somewhere to be spoken of")


if __name__ == "__main__":
    main()
