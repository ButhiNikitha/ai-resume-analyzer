import json
import re
from pathlib import Path

DATA = json.loads((Path(__file__).parents[1] / "data" / "skills.json").read_text())
CATEGORY = {}
ALIASES = {}
for category, entries in DATA["categories"].items():
    for name, alternatives in entries.items():
        CATEGORY[name] = category
        for alias in [name, *alternatives]:
            ALIASES[alias.casefold()] = name

PATTERN = re.compile(r"(?<![\w+#])(?:" +
                     "|".join(map(re.escape, sorted(ALIASES, key=len, reverse=True))) +
                     r")(?![\w+#])", re.I)


def extract(text):
    found = set()
    for match in PATTERN.finditer(text):
        token = match.group()
        if token.lower() in {"go", "c", "ts"} and token.islower():
            continue
        found.add(ALIASES[token.casefold()])
    return found


def related(missing, known):
    return {target: sorted({skill for group in DATA["related"] if target in group
                            for skill in group if skill in known})
            for target in missing if any(target in g and known.intersection(g) for g in DATA["related"])}
