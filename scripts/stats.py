"""Render a self-contained SVG from public GitHub data."""
import json
import subprocess
from collections import Counter
from html import escape
from pathlib import Path

def github(path):
    return json.loads(subprocess.check_output(['gh','api',path]))

user = github('users/sinemsule')
repos = []
for page in range(1, 101):
    batch = github(f'users/sinemsule/repos?type=owner&per_page=100&page={page}')
    repos.extend(r for r in batch if r['visibility']=='public')
    if len(batch)<100:
        break
if not repos:
    raise ValueError('No public repository data')
languages = Counter(r['language'] for r in repos if r['language'] and not r['fork'])
cards = [('Public repos',len(repos)),('Stars',sum(r['stargazers_count'] for r in repos)),('Followers',user['followers'])]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="156" viewBox="0 0 1080 156" font-family="Segoe UI,Arial,sans-serif">']
for i,(label,value) in enumerate(cards):
    svg.append(f'''<g transform="translate({i*202},0)">
    <rect width="190" height="156" rx="16" fill="#0c2134"/>
    <text x="24" y="45" font-size="21" fill="#c1dbed">{label}</text>
    <text x="22" y="119" font-size="62" font-weight="bold" fill="#66e4d1">{value}</text></g>''')
svg.append('<rect x="606" width="474" height="156" rx="16" fill="#0c2134"/><text x="630" y="45" fill="#c1dbed" font-size="21">Top languages</text>')
x = 630
top = sorted(languages.items(),key=lambda t:(-t[1],t[0]))[:3]
for i,(name,n) in enumerate(top):
    color = ['#66e4d1','#8cbffc','#f7c868'][i]
    width = 426*n/sum(v for _,v in top)
    label = escape(name[:10])
    svg.append(f'<rect x="{x:.2f}" y="68" width="{max(1,width-4):.2f}" height="14" rx="5" fill="{color}"/><text x="{630+142*i}" y="122" fill="{color}" font-size="18">{label} · {n}</text>')
    x += width
svg.append('</svg>')
Path('assets/statistics.svg').write_text('\n'.join(svg),encoding='utf8')
print(cards,top)

