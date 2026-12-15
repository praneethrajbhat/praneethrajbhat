"""Generate public repository metrics; no private data or external dependencies."""
import json, os, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter
from xml.sax.saxutils import escape
owner = os.environ.get('GITHUB_REPOSITORY_OWNER', 'praneethrajbhat')
repos=[]
page=1
while True:
    url=f'https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}'
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-stats','X-GitHub-Api-Version':'2022-11-28'}
    if os.environ.get('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as r: batch=json.load(r)
    repos.extend(x for x in batch if not x['private'])
    if len(batch)<100: break
    page+=1
original=[r for r in repos if not r['fork'] and r['name'].lower()!=owner.lower()]
langs=Counter(r['language'] for r in original if r.get('language'))
def t(x,y,s,size=16,color='#e6edf3',weight='normal'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>'
body=t(22,32,'Public repository statistics',20,'#d3ae41','bold')
for i,(label,value) in enumerate([('Original repositories',len(original)),('Stars',sum(r['stargazers_count'] for r in original)),('Forks',sum(r['forks_count'] for r in original))]):
    x=22+i*278
    body+=f'<rect x="{x}" y="48" width="260" height="72" rx="5" fill="#043465"/>'+t(x+15,81,value,26,'#d3ae41','bold')+t(x+15,104,label,14)
body+=t(22,153,'Primary languages by original repository count',16,'#d3ae41','bold')
y=180
for lang,count in langs.most_common(5):
    body+=t(22,y,lang,14)+f'<rect x="230" y="{y-13}" width="{480*count/max(langs.values()):.1f}" height="15" rx="3" fill="#d3ae41"/>'+t(735,y,count,14)
    y+=27
if not langs: body+=t(22,y,'No language data available.',14); y+=27
# Date precision is daily, and commits only occur when content changes.
body+=t(22,y+8,'As of '+datetime.now(timezone.utc).strftime('%Y-%m-%d UTC')+' | excludes forks and profile repository',12,'#aebdca')
Path('profile/stats.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{y+27}" viewBox="0 0 860 {y+27}"><rect width="860" height="{y+27}" rx="9" fill="#0d1117"/><g font-family="Arial, Helvetica, sans-serif">{body}</g></svg>')
