import os, json, datetime, urllib.request
from html import escape

USER = os.environ["GH_USER"]
BIO = "Tulis bio singkatmu di sini"
YEAR = datetime.date.today().year

Q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
name
contributionsCollection(from:$f,to:$t){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount
languages(first:10){edges{size node{name}}}}}}}"""

def fetch():
    body = {"query": Q, "variables": {"u": USER, "f": f"{YEAR}-01-01T00:00:00Z", "t": f"{YEAR}-12-31T23:59:59Z"}}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps(body).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def text(x, y, s, size=14, color="#111", weight=800):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(s))}</text>'

def box(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{color}"/>'

def render(u):
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    months, week = [0]*12, [0]*7
    best = run = 0
    for d in days:
        date, n = datetime.date.fromisoformat(d["date"]), d["contributionCount"]
        months[date.month-1] += n
        week[date.weekday()] += n
        run = run+1 if n else 0
        best = max(best, run)
    repos = u["repositories"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = sorted(langs.items(), key=lambda i: -i[1])[:3]
    name = (u["name"] or USER).split()[0]

    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="600" height="620" viewBox="0 0 600 620" font-family="Arial, sans-serif">',
         box(0, 0, 600, 620, "#111"), '<circle cx="500" cy="100" r="70" fill="#d6ff3f"/>', box(420, 130, 65, 65, "#2b1ee8"),
         text(30, 70, f"{name}'s", 46, "#fff"), text(30, 120, YEAR, 46, "#d6ff3f"), text(30, 170, "Wrapped", 46, "#fff"),
         text(30, 205, BIO, 14, "#ccc", 400),
         box(30, 225, 355, 170, "#d6ff3f"), text(50, 255, "CONTRIBUTIONS"), text(50, 320, cal["totalContributions"], 62)]
    peak = max(months) or 1
    for i, m in enumerate(months):
        h = 3 + 40*m/peak
        s.append(f'<rect x="{50+i*27}" y="{380-h}" width="18" height="{h}" fill="#111" opacity="{1 if m == peak else .35}"/>')
    s += [box(400, 225, 170, 170, "#ff6fb0"), text(420, 255, "LONGEST STREAK"), text(420, 325, best, 62), text(420, 360, "days in a row")]
    for x, color, label, value, fg in [
        (30, "#c3b1ff", "BEST MONTH", datetime.date(2000, months.index(max(months))+1, 1).strftime("%b"), "#111"),
        (213, "#ff6a2b", "BEST DAY", ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][week.index(max(week))], "#111"),
        (396, "#2b1ee8", f"STARS / {repos['totalCount']} REPOS", stars, "#fff")]:
        s += [box(x, 410, 174, 110, color), text(x+18, 438, label, 12, fg), text(x+18, 498, value, 44, fg)]
    s.append(text(30, 555, "TOP LANGUAGES", 13, "#fff"))
    total = sum(v for _, v in top) or 1
    x = 30
    for (lang, v), c in zip(top, ["#d6ff3f", "#ff6fb0", "#c3b1ff"]):
        w = 540*v/total
        s.append(f'<rect x="{x}" y="568" width="{w}" height="14" fill="{c}"/>')
        x += w
    for i, ((lang, v), c) in enumerate(zip(top, ["#d6ff3f", "#ff6fb0", "#c3b1ff"])):
        s.append(text(30+i*180, 605, f"{lang} {100*v//total}%", 14, c))
    return "".join(s) + "</svg>"

if __name__ == "__main__":
    open("wrapped.svg", "w").write(render(fetch()))
