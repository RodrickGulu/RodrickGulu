import json
import os
import re
import urllib.request

USERNAME = "RodrickGulu"
URL = f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=10"

req = urllib.request.Request(URL, headers={"User-Agent": "readme-updater"})
token = os.environ.get("GITHUB_TOKEN")
if token:
    req.add_header("Authorization", f"Bearer {token}")

with urllib.request.urlopen(req) as r:
    repos = json.load(r)

repos = [x for x in repos if not x["fork"] and x["name"] != USERNAME][:5]

lines = []
for x in repos:
    desc = x["description"] or "No description yet"
    lang = x["language"] or "n/a"
    lines.append(f"- [**{x['name']}**]({x['html_url']}) — {desc} `{lang}`")

block = "<!-- REPOS:START -->\n" + "\n".join(lines) + "\n<!-- REPOS:END -->"

with open("README.md", encoding="utf-8") as f:
    content = f.read()

new = re.sub(r"<!-- REPOS:START -->.*?<!-- REPOS:END -->", block, content, flags=re.S)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(new)