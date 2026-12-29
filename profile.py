"""Render the public GitHub profile. Icons from Simple Icons v14 (CC0)."""
import os, json, re, random, textwrap, hashlib, math
from collections import Counter
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
from urllib.request import Request, urlopen
from html import escape

user = "andipampam"
base = "https://github.com/" + user
api = "https://api.github.com/users/" + user
icons = json.loads(Path("icons.json").read_text())
cards = Path("profile/cards")
cards.mkdir(parents=True, exist_ok=True)


def fetch(url):
    headers = {"User-Agent": "Andi-profile"}
    if url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        return response.read().decode()


def collect():
    repos = json.loads(fetch(api + "/repos?type=owner&per_page=100"))
    repos = [r for r in repos if not r["fork"] and not r["private"]]
    languages, dates = Counter(), []
    for repo in repos:
        url = "https://api.github.com/repos/" + user + "/" + repo["name"]
        languages.update(json.loads(fetch(url + "/languages")))
        if repo["size"]:
            commits = json.loads(fetch(url + "/commits?author=" + user + "&per_page=100"))
            dates.extend(c["commit"]["author"]["date"] for c in commits)
    return dict(calendar=fetch("https://github.com/users/" + user + "/contributions"),
                languages=languages, dates=dates, stars=sum(r["stargazers_count"] for r in repos),
                repos=len(repos))


projects = [
    ("Eye Disease Classification", "UAP-Machine-Learning-Eye-Disease",
     "Comparing MobileNetV2 and EfficientNet-B0 on eye images. Grad-CAM shows which regions influence each prediction.",
     "Python", ["MobileNetV2", "EfficientNet-B0", "Grad-CAM"], "Dec 2026"),
    ("RRI Dashboard", "RRI-DASBOARD-KMB",
     "A dashboard project combining Python scripts and Jupyter notebooks for RRI.",
     "Python", ["Python", "Jupyter"], "Sep 2026"),
    ("Case-Based Reasoning", "case-based-reasoning-korupsi",
     "Finding similar corruption cases with TF-IDF and predicting court decisions with an SVM.",
     "Jupyter Notebook", ["TF-IDF", "SVM", "CBR"], "Jun 2026"),
    ("Card Banking", "Card-Banking",
     "A mobile banking prototype for managing accounts across multiple banks in one app.",
     "Dart", ["Flutter", "Dart"], "Nov 2025")
]
stack = "Flutter Dart Python Jupyter TensorFlow Keras Scikit-learn Pandas NumPy OpenCV Git GitHub HTML5 CSS JavaScript C++ CMake Ruby C Swift Kotlin Actions".split()
icons_for = "flutter dart python jupyter tensorflow keras scikitlearn pandas numpy opencv git github html5 css javascript cplusplus cmake ruby c swift kotlin githubactions".split()
links = [
    ("GitHub", user, base, "github"),
    ("Repos", "browse code", base+"?tab=repositories", "github"),
    ("Email", "say hello", "mailto:andipampamm@gmail.com", "gmail"),
    ("Mobile", "Flutter apps", base+"/Pertamina-Apps-1.1", "flutter"),
    ("Notebooks", "experiments", base+"/UAP-Machine-Learning-Eye-Disease", "jupyter"),
    ("Actions", "profile builds", base+"/"+user+"/actions", "githubactions")
]


def activity(data):
    html = data["calendar"]
    counts = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]+>([0-9]+) contribution', html))
    days = {date.fromisoformat(d): int(counts.get(key, 0))
            for d, key in re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[^"]+)"', html)}
    if len(days) < 360 or sum(days.values()) != int(re.search(r'([\d,]+)\s+contributions?\s+in the last year',html)[1].replace(",","")):
        raise ValueError("Incomplete contribution calendar")
    return days


def render(data, theme):
    dark = theme == "dark"
    if dark:
        bg, edge, fg, muted = "#080f1b", "#192a42", "#edf6ff", "#94a8c5"
        blue = ["#101e33","#0c3369","#105ab4","#2385ff","#68bbff"]
    else:
        bg, edge, fg, muted = "#f2f7ff", "#cedef2", "#0b1931", "#516788"
        blue = ["#e1ecfa","#bcd9ff","#72afff","#146ade","#0847a2"]
    accent = blue[3]
    rng = random.Random(7)
    out = []
    markup = []

    def rect(x,y,w,h,color,r=3,delay=None,stroke="none"):
        motion = '' if delay is None else f' style="animation:p 13s {delay:.2f}s infinite"'
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" stroke="{stroke}"{motion}/>')
    def label(x,y,value,size=18,color=None,bold=False,anchor="start"):
        out.append(f'<text x="{x}" y="{y}" fill="{color or fg}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(value))}</text>')
    def icon(key,x,y,size):
        out.append(f'<path transform="translate({x} {y}) scale({size/24})" fill="{accent}" d="{icons[key]}"/>')
    def start(h,w=1280):
        out.clear()
        out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="JetBrains Mono, Menlo, monospace"><style>@keyframes p{{0%{{opacity:0;transform:scale(.25)}}3%,100%{{opacity:1;transform:scale(1)}}}}rect{{transform-box:fill-box;transform-origin:center}}@media(prefers-reduced-motion:reduce){{rect{{animation:none!important}}}}</style>')
        rect(.5,.5,w-1,h-1,bg,14,None,edge)
    def finish(name,alt,width=100,url=None):
        path = f"profile/cards/{name}"
        Path(f"{path}-{theme}.svg").write_text("\n".join(out)+"\n</svg>\n")
        pic = f'<picture><source media="(prefers-color-scheme: dark)" srcset="{path}-dark.svg"><img src="{path}-light.svg" alt="{escape(alt)}" width="{width}%"></picture>'
        markup.append(f'<a href="{url}">{pic}</a>' if url else pic)
    def mosaic(x,y,cols,rows,pitch=18,side=13):
        for i in range(cols):
            for j in range(rows):
                rect(x+i*pitch,y+j*pitch,side,side,blue[rng.choice([0,0,1,2,3,4])],3,i*.045+j*.05)
    def metric(x,y,value,title,note,last=False):
        label(x,y,value,34,accent if last else fg,True)
        label(x,y+24,title,15)
        label(x,y+44,note,13,muted)
    def heading(key,title,note):
        start(110)
        label(40,56,title,28,fg,True)
        label(40,84,note,16,muted)
        mosaic(813,48,24,2)
        finish(key,title)

    start(420)
    # Reserve the original 360 x 360 portrait area as an empty grid.
    for x in range(40):
        for y in range(40):
            rect(44+9*x,30+9*y,8,8,blue[0],2)
    def letter(index,x,y):
        if x>=10:
            return False
        if index==0:
            return (2<=x<=7 and y<2) or (2<=y<4 and x in (1,2,7,8)) or (y>=4 and (x<2 or x>=8 or y in (5,6)))
        if index==1:
            return x<2 or x>=8 or abs(x-1-y*.7)<1.1
        if index==2:
            return x<2 or (x<8 and y in (0,1,9,10)) or (x>=8 and 2<=y<=8)
        return y<2 or y>=9 or x in (4,5)

    for x in range(49):
        for y in range(11):
            index, bit = divmod(x-1,12)
            on = 0<=index<4 and letter(index,bit,y)
            color = blue[4 if dark else 3] if on else rng.choices(blue[:3],[8,3,1])[0]
            rect(450+16*x,38+16*y,13,13,color,3,x*.04+y*.012)
    label(450,292,"Mobile & ML Developer (Flutter | Python)",26,fg,True)
    label(450,330,"@"+user,18,muted)
    label(450,360,"Machine Learning & Computer Vision",16,muted)
    for j in range(3):
        rect(450+j*14,376,10,10,blue[3-j])
    finish("header","ANDI | Flutter & Machine Learning")

    start(356)
    for i in range(3):
        rect(34+20*i,26,12,12,blue[i+1])
    label(116,38,"~/"+user+" $ git log --graph",16,muted)
    messages = ["classifying eye diseases with MobileNetV2 and EfficientNet-B0",
                "building the RRI dashboard in Python",
                "matching court decisions with TF-IDF and SVM",
                "prototyping a multi-bank app with Flutter"]
    for i,msg in enumerate(messages):
        y=130+i*62
        if i<3:
            rect(58,y,4,61,blue[2])
        rect(52,y-14,16,16,blue[3 if not i else 2],4,.4+i*.55)
        label(96,y,hashlib.sha1(msg.encode()).hexdigest()[:7],18,accent,True)
        if not i:
            rect(188,y-18,141,26,blue[1],6)
            label(197,y,"(HEAD -> main)",14,fg,True)
        label(345 if not i else 188,y,msg,18)
        label(1240,y,projects[i][-1],15,muted,False,"end")
    finish("about","About Andi as a git log")

    start(510)
    label(40,50,"stack",20,fg,True)
    label(112,50,"22 tools I build with",15,muted)
    for i,(tool,key) in enumerate(zip(stack,icons_for)):
        x=40+i%8*152
        y=84+i//8*134
        rect(x,y,136,118,blue[0],10,i*.065,edge)
        icon(key,x+44,y+20,48)
        label(x+68,y+98,tool,15,fg,False,"middle")
    finish("stack",", ".join(stack))

    days=activity(data)
    dates=[datetime.fromisoformat(t.replace("Z","+00:00")).astimezone(timezone.utc) for t in data["dates"]]
    start(330,630)
    label(30,42,"stats",20,fg,True)
    stats=[("commits",len(dates)),("active days",sum(bool(v) for v in days.values())),("stars",data["stars"]),("languages",len(data["languages"])),("repos",data["repos"])]
    for i,(key,n) in enumerate(stats):
        x=87+i*114
        levels=round(8*math.log1p(n)/math.log1p(max(v for _,v in stats)))
        for j in range(levels):
            rect(x-22,245-j*17,44,14,blue[min(4,1+j//2)],3,i*.18+j*.06)
        label(x,252-levels*17,n,17,fg,True,"middle")
        label(x,290,key,14,muted,False,"middle")
    finish("stats","Public repository stats",49)

    start(330,630)
    label(30,42,"languages",20,fg,True)
    langs=Counter(data["languages"])
    parts=langs.most_common(5)
    parts.append(("Other",sum(langs.values())-sum(v for _,v in parts)))
    colors=[blue[4],blue[3],blue[2],blue[1],muted,edge]
    k=0
    total=0
    for i,(key,n) in enumerate(parts):
        percent=100*n/sum(langs.values())
        total+=percent
        while k<round(total):
            rect(30+k%10*24,66+k//10*24,20,20,colors[i],4,k*.02)
            k+=1
        y=88+i*36
        rect(318,y-14,16,16,colors[i],4)
        label(346,y,key,17)
        label(600,y,f"{percent:.1f}%",17,fg,True,"end")
    label(318,306,"each square = 1% of my code",13,muted)
    finish("languages","Languages by code size",49)

    ordered=sorted(days)
    best=current=[]
    for day in ordered:
        current=current+[day] if days[day] else []
        if len(current)>len(best):
            best=current
    if not current and len(ordered)>1 and days[ordered[-2]]:
        current=[ordered[-2]]
        while days.get(current[0]-timedelta(days=1)):
            current.insert(0,current[0]-timedelta(days=1))
    def span(seq):
        return seq[0].strftime("%b %d, %Y")+" - "+seq[-1].strftime("%b %d, %Y") if seq else "start one today"
    def level(n,peak):
        return math.ceil(4*n/max(peak,1))
    start(330)
    label(40,50,"streak",20,fg,True)
    first=ordered[0]-timedelta(days=(ordered[0].weekday()+1)%7)
    positions=[]
    peak=max(days.values())
    for d in ordered:
        col,row=divmod((d-first).days,7)
        x,y=40+col*15,100+row*15
        if d.day<=7 and row==0 and col<51:
            label(x,88,d.strftime("%b"),12,muted)
        rect(x,y,13,13,blue[level(days[d],peak)],3,col*.03,fg if d in best else "none")
        if days[d]:
            positions.append((col*16+5,row*16+5))
    label(40,243,"Less",12,muted)
    for i,c in enumerate(blue):
        rect(80+i*18,233,13,13,c)
    label(178,243,"More",12,muted)
    rect(310,232,15,15,blue[4],4,None,fg)
    label(334,243,f"longest streak: {len(best)} days",12,muted)
    metric(920,104,sum(days.values()),"contributions in the last year",span(ordered))
    metric(920,190,f"{len(current)} days","current streak",span(current))
    metric(920,276,f"{len(best)} days","longest streak",span(best),True)
    finish("streak","Contribution history and streaks")

    start(372)
    label(40,50,"week",20,fg,True)
    label(108,50,"when I commit, UTC time",15,muted)
    grid=Counter((d.weekday(),d.hour) for d in dates)
    busiest=max(grid.values(),default=0)
    for i in range(7):
        label(40,111+i*34,("Mon","Tue","Wed","Thu","Fri","Sat","Sun")[i],13,muted)
        for j in range(24):
            if not i and j%3==0:
                label(88+j*34,80,f"{j%12 or 12}{'am' if j<12 else 'pm'}",12,muted)
            rect(88+j*34,92+i*34,28,28,blue[level(grid[i,j],busiest)],5,j*.04+i*.08)
    hours=Counter(d.hour for d in dates)
    weekdays=Counter(d.strftime("%A") for d in dates)
    if dates:
        hour,hits=hours.most_common(1)[0]
        weekday,hits_day=weekdays.most_common(1)[0]
        metric(960,104,f"{hour%12 or 12} {'AM' if hour<12 else 'PM'}","busiest hour",f"{hits} commits")
        metric(960,190,weekday,"busiest day",f"{hits_day} commits")
        night=sum(n for h,n in hours.items() if h>=22 or h<6)
        metric(960,276,f"{night/len(dates):.0%}","of commits at night","10 PM to 5 AM",True)
    finish("heatmap","Commit hours by weekday, UTC")

    heading("projects-heading","projects","things I built, tap a card to open the repo")
    for i,(title,repo,desc,language,tags,_) in enumerate(projects,1):
        start(220,630)
        mosaic(566,26,2,2,17)
        label(30,52,title,26,fg,True)
        for j,line in enumerate(textwrap.wrap(desc,54)):
            label(30,90+j*24,line,16,muted)
        rect(30,152,12,12,accent)
        label(50,164,language,15)
        x=30
        for tag in tags:
            w=len(tag)*8+22
            rect(x,182,w,26,blue[0],6,None,edge)
            label(x+11,200,tag,13)
            x+=w+10
        label(600,201,"view repo >",14,accent,True,"end")
        finish("project-"+str(i),title+": "+desc,49,base+"/"+repo)
    markup.append('\n<p align="center"><a href="'+base+'?tab=repositories">all repositories</a></p>\n')
    heading("snake-heading","contribution snake","it eats my contribution graph, twice a day")
    start(192,880)
    for d in ordered:
        x,y=divmod((d-first).days,7)
        rect(16+x*16,32+y*16,11,11,blue[level(days[d],peak)],2)
    route=[(-11,5)]
    for x,y in positions+[(853,101)]:
        a,b=route[-1]
        for _ in range((abs(x-a)+abs(y-b))//16):
            if a!=x:
                a+=16 if a<x else -16
            else:
                b+=16 if b<y else -16
            route.append((a,b))
    for x,y in positions:
        at=route.index((x,y))/len(route)
        out.append(f'<rect x="{x+11}" y="{y+27}" width="11" height="11" rx="2" fill="{blue[0]}"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;{at:.5f};0.99;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/></rect>')
    path="M"+" ".join(f"{x+16},{y+32}" for x,y in route)
    for i in range(5):
        out.append(f'<rect x="-6" y="-6" width="12" height="12" rx="3" fill="{blue[4 if not i else 3]}"><animateMotion dur="12s" begin="{-12+i*12/len(route):.3f}s" repeatCount="indefinite" path="{path}"/></rect>')
    finish("snake","Snake following the contribution calendar")
    for i,(title,sub,url,key) in enumerate(links,1):
        start(100,240)
        rect(18,24,52,52,blue[0],10)
        icon(key,28,34,32)
        mosaic(194,14,3,2,12,8)
        label(84,50,title,17,fg,True)
        label(84,72,sub,13,muted)
        finish("link-"+str(i),title+" — "+sub,32,url)

    start(180)
    label(40,60,"$ git push origin main",22,fg,True)
    for i in range(50):
        rect(40+i*22,92,16,16,blue[4 if i%7==6 else 3],4,1.6+i*.05)
    label(1240,126,"100%",14,muted,False,"end")
    label(40,154,"✓  Everything up-to-date",20,accent,True)
    finish("footer","git push origin main — Everything up-to-date")
    Path("README.md").write_text('<div align="center">\n\n'+"\n".join(markup)+'\n\n</div>\n')


if __name__ == "__main__":
    import sys
    data = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else collect()
    for mode in ("light","dark"):
        render(data,mode)
