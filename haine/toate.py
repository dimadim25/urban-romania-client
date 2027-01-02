#!/usr/bin/env python3
"""Descarca fiecare personaj Rocketbox, il converteste, il verifica si ii face pozele. toate.py <folder lucru> <folder iesire> <blender> [numar paralel]"""
import json, os, re, shutil, subprocess, sys, urllib.parse as q, urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
L, O, B = sys.argv[1:4]; P = int(sys.argv[4]) if len(sys.argv) > 4 else 2; AICI = os.path.dirname(os.path.abspath(__file__)); R = 'https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'
A = f'{L}/arbore.json'
if not os.path.exists(A): open(A, 'wb').write(u.urlopen('https://api.github.com/repos/microsoft/Microsoft-Rocketbox/git/trees/master?recursive=1', timeout=60).read())
F = {}
for t in json.load(open(A))['tree']:
    m = re.match(r'Assets/Avatars/(Adults|Professions)/(\w+)/', t['path'])
    if m and (m[1] == 'Adults' or m[2].startswith('Business_')) and (t['path'].endswith(f'/Export/{m[2]}.fbx') or re.search(r'_color\w*\.tga$', t['path'])): F.setdefault(m[2], []).append(t['path'])
def una(n):
    s = re.sub(r'(\w)\w*?ale_|dult_|arty_|usiness_', lambda m: m[1] or '', n).lower().replace('_', ''); s = n.replace('Female', 'f').replace('Male', 'm').replace('_Adult_', 'a').replace('_Party_', 'p').replace('Business_', 'b').replace('_', '').lower()
    if os.path.exists(f'{O}/{s}.ok'): return f'{s} gata'
    d = f'{L}/{n}'; os.makedirs(d, exist_ok=True); j = f'{O}/{s}.log'
    try:
        for p in F[n]:
            f = d + '/' + p.split('/')[-1]
            if not os.path.exists(f): b = u.urlopen(R + q.quote(p), timeout=90).read(); open(f, 'wb').write(b)
        with open(j, 'w') as g:
            for c in (['haine.py', '--', d, s, O], ['proba.py', '--', O, s, f'{O}/{s}.png'], ['proba.py', '--', O, s, f'{O}/{s}_meniu.png', 'meniu']): subprocess.run([B, '-P', f'{AICI}/{c[0]}', *c[1:]], stdout=g, stderr=subprocess.STDOUT, timeout=240)
        t = open(j).read(); bine = t.count('POZA') == 2 and 'GATA' in t and 'Error' not in t
        if bine: open(f'{O}/{s}.ok', 'w').close(); shutil.rmtree(d)
        return f'{s} ' + ('ok ' + re.search(r'GATA.*', t)[0] if bine else 'PICAT ' + ' | '.join(re.findall(r'\w*Error.*', t)[:2]))
    except Exception as e: return f'{s} PICAT {e}'
with T(P) as e: [print(x, flush=True) for x in e.map(una, sorted(F))]
