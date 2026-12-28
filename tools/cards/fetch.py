#!/usr/bin/env python3
"""Refresh tools/cards/data.json from GitHub: public repositories, languages and contributions.
Runs in GitHub Actions with the workflow's own token. Standard library only."""
import json, os, urllib.request
from pathlib import Path

LOGIN = "Esmaileldeeb"
QUERY = """query($login: String!) { user(login: $login) {
  repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) { nodes {
    name pushedAt primaryLanguage { name } languages(first: 20) { edges { size node { name } } } } }
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { date contributionCount } } } } } }"""

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
    headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-cards"})
with urllib.request.urlopen(request, timeout=30) as response:
    reply = json.load(response)
if reply.get("errors"):
    raise SystemExit(reply["errors"])

user = reply["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]
data = {
    "login": LOGIN,
    "repos": [{"name": r["name"], "language": (r["primaryLanguage"] or {}).get("name"), "pushed_at": r["pushedAt"],
               "languages": {e["node"]["name"]: e["size"] for e in r["languages"]["edges"]}} for r in user["repositories"]["nodes"]],
    "contributions": {"total": calendar["totalContributions"],
                      "weeks": [[{"date": d["date"], "count": d["contributionCount"]} for d in w["contributionDays"]] for w in calendar["weeks"]]},
}
Path(__file__).with_name("data.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
print(f"{len(data['repos'])} public repositories, {data['contributions']['total']} contributions")
