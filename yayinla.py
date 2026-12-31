#!/usr/bin/env python3
"""python3 yayinla.py <id>: sayfayı ve metinleri main dalına, videoları, kapakları ve metinleri medya-sabah ya da medya-aksam dalına yükler.
Yeniden çalıştırmak güvenlidir."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
K = Path(__file__).resolve().parent; REPO = 'ABGokhan/ekran92'
def calis(*a, **k): return subprocess.run(list(map(str, a)), cwd=K, text=True, capture_output=True, **k)
def git(*a):
    r = calis('git', *a)
    if r.returncode: sys.exit(f'git {a[0]} hatası:\n{r.stderr[-1500:]}')
    return r.stdout
i = sys.argv[1]; C = K / 'cikti' / i; D = json.loads((K / f'veri/{i}.json').read_text())
(K / 'arsiv' / i).mkdir(parents=True, exist_ok=True)
shutil.copy(C / 'index.html', K / 'index.html'); shutil.copy(C / 'metinler.md', K / 'arsiv' / i / 'metinler.md')
git('add', '-A')
if git('status', '--porcelain').strip(): git('commit', '-q', '-m', f"{D['tarih']} {D['baski']}")
if '--ilk' not in sys.argv: git('pull', '-q', '--rebase', 'origin', 'main')
git('push', '-q', '-u', 'origin', 'HEAD:main'); print('main dalı güncel')
# Medya: yalnız son sabah/akşam baskısını tutan tek işlemelik dal. Yalnız bu iki dal üzerine yazılır, main'e asla.
dal = 'medya-' + i.rsplit('-', 1)[1]
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    for f in sorted(C.glob('*/*')):
        if f.suffix in ('.mp4', '.jpg', '.md'): (t / f.parent.name).mkdir(exist_ok=True); shutil.copy(f, t / f.parent.name / f.name)
    sat = [f'# {D["tarih"]} {D["baski"]}', '', '| İçerik | Reels | X | Kapak | Metin |', '| --- | --- | --- | --- | --- |']
    for d in sorted(p for p in t.iterdir() if p.is_dir()):
        v = lambda n, a: f'[{a}]({d.name}/{n})' if (d / n).exists() else '-'
        sat.append(f'| {d.name} | {v("reels.mp4", "video")} | {v("x.mp4", "video")} | {v("kapak.jpg", "görsel")} | {v("metin.md", "metin")} |')
    (t / 'README.md').write_text('\n'.join(sat) + '\n\nBu dal her gün yenilenir, yalnız son baskıyı tutar. Ekran 92 kurmaca bir kanaldır. Haberler gerçek, görüntüler çizim, ses yapay.\n')
    def g(*a):
        r = subprocess.run(['git', *a], cwd=t, text=True, capture_output=True)
        if r.returncode: sys.exit(f'medya {a[0]} hatası:\n{r.stderr[-1500:]}')
    g('init', '-q', '-b', dal); g('add', '-A'); g('commit', '-q', '-m', f'{D["tarih"]} {D["baski"]} medyası')
    g('push', '-q', '--force', f'https://github.com/{REPO}.git', f'{dal}:{dal}')
    sha = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=t, text=True, capture_output=True).stdout.strip()
# Buffer planına, bu baskının işlemesine sabitlenmiş adresleri yaz (dal adresi önbellekten eski dosyayı verebilir)
B = C / 'buffer.json'; P = json.loads(B.read_text())
for p in P:
    for f in p['dosyalar']:
        f['url'] = f'https://raw.githubusercontent.com/{REPO}/{sha}/{f["yol"]}'; f['ad'] = f"{i}-{p['ad']}-{Path(f['yol']).name}"
B.write_text(json.dumps(P, ensure_ascii=False, indent=1)); print('buffer planı:', B)
print(f'medya: https://github.com/{REPO}/tree/{dal}')
