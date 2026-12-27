"""Build the two GitHub activity cards from public data only."""
from collections import Counter
from datetime import date
from urllib.request import Request, urlopen
import json
import re
import math
from pathlib import Path
from html import escape
import xml.etree.ElementTree as ET
out=Path('assets/terminal');out.mkdir(exist_ok=True)
def txt(x,y,v,s=18,c=None,a='start',b=400,extra=''):
 return f'<text x="{x}" y="{y}" font-size="{s}" fill="{c or fg}" text-anchor="{a}" font-weight="{b}" {extra}>{escape(v)}</text>'
def rect(x,y,w,h,r=10,c=None,edge=None,inner=''):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c or panel}" stroke="{edge or line}">{inner}</rect>'
def ani(k,v,d):
 return f'<animate attributeName="{k}" values="{v}" dur="{d}s" repeatCount="indefinite"/>'
def fade(v,i):
 return f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{i/(i+.42):.4f};1" dur="{i+.42:.2f}s" fill="freeze"/>{v}</g>'
def save(n,h,title,z,w=1180):
 grad=''.join(f'<stop offset="{i/2}" stop-color="{colors[i]}">'+ani('stop-color',';'.join((colors*3)[i:i+4]),12)+'</stop>' for i in range(3))
 defs=f'<defs><linearGradient id="g">{grad}</linearGradient><linearGradient id="p" x2="0" y2="1"><stop stop-color="{fg}"/><stop offset="1" stop-color="{cyan}"/></linearGradient></defs>'
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Consolas,DejaVu Sans Mono,monospace" role="img"><title>{escape(title)}</title>{defs}'+rect(2,2,w-4,h-4,19 if h>50 else 10,bg,'url(#g)').replace('<rect','<rect stroke-width="2"')+z+'</svg>'
 ET.fromstring(svg);(out/f'{n}-{theme}.svg').write_text(svg)
def header(name):
 return f'<path d="M3 53H1177" stroke="{line}"/>'+''.join(f'<circle cx="{32+i*22}" cy="27" r="6" fill="#{c}"/>' for i,c in enumerate(['ff5f57','febc2e','28c840']))+txt(104,33,name,16,muted)

USER = 'Shubhankarmaity'


def fetch(url):
    req = Request(url, headers={'User-Agent': 'profile-activity', 'Accept-Language': 'en'})
    with urlopen(req, timeout=30) as response:
        return response.read().decode()


def calendar(html):
    counts = dict(re.findall(r'<tool-tip[^>]* for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', html))
    daily = {}
    for cell in re.findall(r'<td\b[^>]*data-date="[^"]+"[^>]*>', html):
        fields = dict(re.findall(r'([\w-]+)="([^"]*)"', cell))
        value = counts[fields['id']]
        daily[date.fromisoformat(fields['data-date'])] = 0 if value == 'No' else int(value.replace(',', ''))
    dates = sorted(daily)[-365:]
    if len(dates) != 365 or (dates[-1] - dates[0]).days != 364:
        raise ValueError('Incomplete calendar. Keeping previous cards.')
    return dates, [daily[d] for d in dates]


def draw(html, repos):
    global theme, bg, panel, line, fg, muted, purple, cyan, green, colors
    if not repos:
        raise ValueError("Empty repository list")
    dates, days = calendar(html)
    run = best = 0
    for count in days:
        run = run + 1 if count else 0
        best = max(best, run)
    langs = Counter(r['language'] for r in repos if r['language'])
    weeks = [sum(days[i:i+7]) for i in range(365-182,365,7)]
    top = max(30, math.ceil(max(weeks)/30)*30)
    summary = f'{sum(days):,} contributions in 365 days, {best} days longest streak, {len(repos)} public repositories'
    for theme in ('dark','light'):
        bg,panel,line,fg,muted,purple,cyan,green=('#030712','#0b1220','#334155','#f1f5f9','#a3b3c8','#b499ff','#35d6ee','#34d399') if theme=='dark' else ('#f8fafc','#ffffff','#cbd5e1','#0f172a','#475569','#6d28d9','#036983','#047857')
        colors = [purple,cyan,green]
        z = header('~/github/activity') + txt(1145,33,dates[-1].strftime('365 days ending %d %b %Y'),16,muted,'end')
        metrics = [('Contributions',f'{sum(days):,}'),('Active days',sum(bool(v) for v in days)),
                   ('Longest streak',f'{best} days'),('Public repos',len(repos))]
        for i,(label,value) in enumerate(metrics):
            x = 26 + i*286
            tile = rect(x,76,270,109,14) + txt(x+21,110,label,18,muted)
            z += fade(tile + txt(x+21,160,str(value),37,[cyan,purple,green,fg][i],b=700),.05+.13*i)
        z += rect(26,204,684,299,14) + rect(726,204,428,299,14)
        z += txt(50,245,'Weekly contributions',22,b=700) + txt(682,244,'26 weeks',16,muted,'end')
        z += txt(750,245,'Repos by primary language',21,b=700)
        for j in range(4):
            y = 438-51*j
            z += txt(85,y+5,str(top*j//3),15,muted,'end') + f'<path stroke="{line}" d="M96 {y}H682"/>'
        points = [(100+i*23,round(438-v*153/top,1)) for i,v in enumerate(weeks)]
        path = 'M'+' L'.join(f'{x} {y}' for x,y in points)
        z += '<defs><linearGradient id="fill" x2="0" y2="1">'+f'<stop stop-color="{cyan}" stop-opacity=".32"/><stop offset="1" stop-color="{cyan}" stop-opacity=".02"/></linearGradient></defs>'
        z += f'<path d="{path} V438 H100 Z" fill="url(#fill)"/>'
        z += f'<path d="{path}" stroke="url(#g)" stroke-width="3.5" stroke-linejoin="round" fill="none" stroke-dasharray="2400 2400"><animate attributeName="stroke-dashoffset" from="2400" to="0" dur="1.9s" fill="freeze"/></path>'
        for i,(x,y) in enumerate(points):
            z += fade(f'<circle cx="{x}" cy="{y}" r="3" fill="{cyan}"/>',.08+i*.068)
            if i%5 == 0:
                z += txt(x,475,dates[-176+i*7].strftime('%d %b'),15,muted,'middle')
        z += f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="{green}" stroke-width="2">'+ani('r','5;12',2)+ani('opacity','1;0',2)+'</circle>'
        for i,(name,count) in enumerate(sorted(langs.items(),key=lambda p:(-p[1],p[0]))[:5]):
            y = 290 + 43*i
            label = name if len(name)<=13 else name[:12]+'…'
            w = round(177*count/max(langs.values()))
            z += txt(750,y,label,17) + txt(1127,y,str(count),18,fg,'end',700)
            z += rect(908,y-12,177,10,5,line,'none')
            z += rect(908,y-12,w,10,5,colors[i%3],'none',f'<animate attributeName="width" from="0" to="{w}" dur="{1+i*.22}s" fill="freeze"/>')
        z += txt(34,544,'git log --graph',16,green) + txt(1144,544,'github.com/'+USER,16,muted,'end')
        save('activity',568,summary,z)


if __name__ == '__main__':
    repos = []
    page = 1
    while True:
        batch = json.loads(fetch(f'https://api.github.com/users/{USER}/repos?per_page=100&page={page}'))
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    draw(fetch(f'https://github.com/users/{USER}/contributions'), repos)
