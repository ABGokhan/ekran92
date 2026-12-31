#!/usr/bin/env python3
"""python3 yayinla.py <id>: sayfayı ve metinleri main dalına, videoları ve kapakları aynı adlı GitHub sürümüne (Release) yükler.
Yeniden çalıştırmak güvenlidir: var olan sürüm ve dosyalar atlanır."""
import json, shutil, subprocess, sys
from pathlib import Path
K = Path(__file__).resolve().parent; REPO = 'ABGokhan/ekran92'
def calis(*a, **k): return subprocess.run(list(map(str, a)), cwd=K, text=True, capture_output=True, **k)
def git(*a):
    r = calis('git', *a)
    if r.returncode: sys.exit(f'git {a[0]} hatası:\n{r.stderr[-1500:]}')
    return r.stdout
def api(*a):
    r = calis('gh', 'api', *a); return (json.loads(r.stdout) if r.stdout.strip().startswith(('{', '[')) else {}), r.returncode, r.stderr[-400:]
i = sys.argv[1]; C = K / 'cikti' / i; D = json.loads((K / f'veri/{i}.json').read_text())
(K / 'arsiv' / i).mkdir(parents=True, exist_ok=True)
shutil.copy(C / 'index.html', K / 'index.html'); shutil.copy(C / 'metinler.md', K / 'arsiv' / i / 'metinler.md')
git('add', '-A')
if git('status', '--porcelain').strip(): git('commit', '-q', '-m', f"{D['tarih']} {D['baski']}")
if '--ilk' not in sys.argv: git('pull', '-q', '--rebase', 'origin', 'main')
git('push', '-q', '-u', 'origin', 'HEAD:main'); print('main dalı güncel')
s, k, h = api(f'repos/{REPO}/releases/tags/{i}')
if k:
    s, k, h = api(f'repos/{REPO}/releases', '-f', f'tag_name={i}', '-f', 'target_commitish=main', '-f', f"name={D['tarih']} {D['baski']}", '-f', f"body=Reels ve X videoları, kapaklar. Metinler: arsiv/{i}/metinler.md\n\nEkran 92 kurmaca bir kanaldır. Haberler gerçek, görüntüler çizim, ses yapay.")
    if k: sys.exit('SÜRÜM AÇILAMADI: ' + h)
var = {a['name'] for a in s.get('assets', [])}; kotu = []
for f in sorted(C.glob('*/*')):
    if f.suffix not in ('.mp4', '.jpg'): continue
    ad = f'{f.parent.name}-{f.name}'
    if ad in var: continue
    tur = 'video/mp4' if f.suffix == '.mp4' else 'image/jpeg'
    _, k, h = api('--method', 'POST', f"https://uploads.github.com/repos/{REPO}/releases/{s['id']}/assets?name={ad}", '-H', f'Content-Type: {tur}', '--input', f)
    print(('yüklendi ' if not k else 'YÜKLENEMEDİ ') + ad, h if k else '', flush=True)
    if k: kotu.append(ad)
print('sürüm:', s.get('html_url'))
if kotu: sys.exit(f'{len(kotu)} dosya yüklenemedi')
