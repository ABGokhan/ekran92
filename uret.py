#!/usr/bin/env python3
"""Ekran 92 üreticisi.

  python3 uret.py veri/2027-01-01-sabah.json            sayfa + bütün sosyal medya içeriği
  python3 uret.py veri/... --denetle                    yalnız veriyi denetler
  python3 uret.py veri/... --yalniz sayfa|genel|<slug>  tek parça

Çıktı: cikti/<id>/index.html, cikti/<id>/genel/, cikti/<id>/<NN-slug>/
"""
import argparse, base64, glob, hashlib, json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

K = Path(__file__).resolve().parent
ONB = K / '.onbellek'
FPS, R = 30, 44100
ZEMIN, YAZI = '#b8b8b8', '#000'
NOT = 'Ekran 92 kurmaca bir kanaldır. Haberler gerçek, görüntüler çizim, ses yapay.'
RENKLER = 'kirmizi altin yesil haki mavi gri kum koyu'.split()
KENTLER = 'İSTANBUL ANKARA İZMİR ANTALYA ADANA KONYA'.split()

def sahneler():
    s = (K / 'motor/sablon.html').read_text()
    return re.findall(r'^(\w+):\(\)=>shot\(', s, re.M)

# ---------- veri ----------
def x_uzunluk(m):
    m = re.sub(r'https?://\S+', 'u' * 23, m)
    return sum(1 if ord(c) < 0x1100 or 0x2000 <= ord(c) <= 0x201F else 2 for c in m)

def denetle(D):
    h = []
    def sart(k, m):
        if not k: h.append(m)
    for a in 'id tarih gun baski yil acilis kapanis soru genel haberler x_genel reels_genel gonderi_genel'.split(): sart(a in D, f'eksik alan: {a}')
    if h: return h
    sart(re.fullmatch(r'\d{4}-\d\d-\d\d-(sabah|aksam)', D['id']), 'id biçimi YYYY-AA-GG-sabah|aksam olmalı')
    sg = [x['slug'] for x in D['haberler']]
    sart(len(set(sg)) == len(sg), 'slug tekrarı'); sart(5 <= len(sg) <= 9, '5-9 haber olmalı')
    sart(len(D['kapanis']['baslik']) <= 14, 'kapanis.baslik en çok 14 karakter')
    sart(len(D['soru']) <= 40, 'soru en çok 40 karakter')
    hassas = {x['slug'] for x in D['haberler'] if x.get('hassas')}
    sart(2 <= len(D['genel']) <= 5 and set(D['genel']) <= set(sg) - hassas, 'genel: 2-5 slug, hassas haber olamaz')
    sah = sahneler()
    for x in D['haberler']:
        n = x['slug']
        sart(re.fullmatch(r'[a-z0-9-]{2,30}', n), f'{n}: slug yalnız a-z 0-9 -')
        sart(x['tur'] in ('haber', 'spor', 'piyasa', 'hava'), f'{n}: tur')
        sart(2 <= len(x['cumleler']) <= 4, f'{n}: 2-4 cümle'); sart(len(x['sosyal']) == 2, f'{n}: sosyal tam 2 cümle')
        for c in x['cumleler'] + x['sosyal']:
            sart(len(c['yazi']) <= 190, f'{n}: uzun cümle')
            sart(not re.search(r'\d', c.get('oku', c['yazi'])), f'{n}: "oku" rakam içeremez: {c["yazi"][:40]}')
        for c in x['sosyal']: sart(len(c['yazi']) <= 85, f'{n}: sosyal cümle en çok 85 karakter ({len(c["yazi"])})')
        sart(x['kaynak'] and all(re.match(r'https?://', k[1]) for k in x['kaynak']), f'{n}: kaynak linki')
        if x['tur'] != 'hava':
            sart(len(x['kabartma']) <= 12, f'{n}: kabartma en çok 12 karakter'); sart(x['renk'] in RENKLER, f'{n}: renk {RENKLER}')
            sart(1 <= len(x['panel']) <= 2 and all(len(l) <= 24 for l in x['panel']), f'{n}: panel 1-2 satır, en çok 24')
        if x['tur'] in ('haber', 'spor'):
            sart(x['gorsel'] in sah, f'{n}: gorsel şunlardan biri: {sah}')
            sart(1 <= len(x['bant']) <= 2 and all(len(l) <= 28 for l in x['bant']), f'{n}: bant 1-2 satır, en çok 28')
        if x['tur'] == 'piyasa': sart(len(x['tablo']) == 4, f'{n}: tablo 4 satır')
        if x['tur'] == 'hava': sart(set(x['derece']) == set(KENTLER), f'{n}: derece {KENTLER}')
        sart(len(x['x_metin']) == 2, f'{n}: x_metin 2 adet')
        for m in x['x_metin'] + [x['x_video']]: sart(x_uzunluk(m) <= 280, f'{n}: X metni 280 üstü ({x_uzunluk(m)})')
    for m in D['x_genel'] + [D['x_video_genel']]: sart(x_uzunluk(m) <= 280, f'x_genel 280 üstü ({x_uzunluk(m)})')
    for ad, m in [('reels_genel', D['reels_genel']), ('gonderi_genel', D['gonderi_genel'])] + [(x['slug'] + ' reels', x['reels']) for x in D['haberler'] if not x.get('hassas')]:
        n = len(re.findall(r'#\w+', m)); sart(1 <= n <= 5, f'{ad}: 1-5 etiket olmalı, Instagram sınırı 5 ({n})'); sart(len(m) <= 1900, f'{ad}: açıklama çok uzun')
    return h

def ustyazi(y):
    ek = {0: 'ın', 1: 'in', 2: 'nin', 3: 'ün', 4: 'ün', 5: 'in', 6: 'nın', 7: 'nin', 8: 'in', 9: 'un'}[y % 10]
    if y % 10 == 0: ek = {10: 'un', 20: 'nin', 30: 'un', 40: 'ın', 50: 'nin', 60: 'ın', 70: 'in', 80: 'in', 90: 'ın', 0: 'ün'}[y % 100]
    return [f'{y}’{ek} haberleri', '1992’de yayınlansaydı?']

# ---------- ses ----------
_v = None
def oku(c):
    """cümleyi seslendirir, 44.1 kHz wav yolunu döndürür (önbellekli)"""
    global _v
    m = c.get('oku', c['yazi']).replace('’', "'")
    y = ONB / 'konusma' / (hashlib.sha1(m.encode()).hexdigest()[:16] + '.wav')
    if y.exists(): return y
    try: from piper_tts import PiperVoice, SynthesisConfig
    except ImportError: from piper import PiperVoice, SynthesisConfig
    if _v is None: _v = PiperVoice.load(str(ONB / 'ses-modeli/tr_TR-fahrettin-medium.onnx'))
    p = list(_v.synthesize(m, SynthesisConfig(length_scale=1.05, noise_scale=.4, noise_w_scale=.6)))
    r = p[0].sample_rate
    x = np.concatenate([q for k in p for q in (k.audio_float_array, np.zeros(int(r * .25)))])
    y.parent.mkdir(parents=True, exist_ok=True); ham = y.with_suffix('.ham.wav')
    wavfile.write(ham, r, (x / abs(x).max() * .9 * 32767).astype('int16'))
    ff('-i', ham, '-af', 'highpass=f=130,equalizer=f=2600:t=q:w=1:g=4,lowpass=f=6500,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-17:TP=-2', '-ar', R, '-ac', 1, y)
    ham.unlink(); return y

def ff(*a): subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)
def sure(p): r, x = wavfile.read(p); return len(x) / r
def yukle(p):
    c = ONB / 'pcm' / (Path(p).stem + '.wav')
    if Path(p).suffix == '.wav': c = Path(p)
    return wavfile.read(c)[1] / 32768

def b64(p): return base64.b64encode(Path(p).read_bytes()).decode()

# ---------- sayfa ----------
def json_js(o): return json.dumps(o, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '').replace('\u2029', '')
def sayfa(D, cik):
    s = (K / 'motor/sablon.html').read_text()
    c = [D['acilis'], *[c for h in D['haberler'] for c in h['cumleler']], D['kapanis']]
    vo = []
    for q in c:
        w = oku(q); m = w.with_suffix('.mp3')
        if not m.exists(): ff('-i', w, '-ar', 22050, '-ac', 1, '-b:a', '40k', m)
        vo.append([round(sure(w) + .1, 2), b64(m)])
    v = 'const D=' + json_js({k: D[k] for k in ('tarih', 'acilis', 'kapanis', 'haberler', 'soru')}) + ';\n/* [saniye, MP3 base64] */\nconst VO=' + json.dumps(vo).replace('], [', '],\n[') + ';\nconst SES=' + json.dumps({k: b64(K / f'ses/{k}.mp3') for k in ('open', 'pops', 'end', 'haber', 'hava')}) + ';'
    s = s.replace('/*VERI*/', v).replace('/*VIDEO*/', '').replace('{{TARIH}}', f"{D['tarih']} {D['gun']}").replace('{{BASKI}}', D['baski'])
    cik.mkdir(parents=True, exist_ok=True); (cik / 'index.html').write_text(s)
    print('sayfa', round(len(s) / 1e6, 2), 'MB', flush=True)

# ---------- video ----------
def zaman(D, sec, genel):
    """kesmeler (t, sahne, yarı, yumuşak, süre), konuşmalar (t, cümle), bitiş"""
    H = {h['slug']: h for h in D['haberler']}; kes = [(0, 1, 0, 1, 0)]; kon = []
    def soyle(c, t): kon.append((t, c)); return t + sure(oku(c))
    t = soyle(D['acilis'], 1.1) if genel else 1.6
    for i, s in enumerate(sec):
        h = H[s]; a, b = h['sosyal']; n = i + 2
        kes.append((t, n, 0, 0, 0)); e = soyle(a, t + .6)
        if h['tur'] == 'hava': kes.append((max(t + 1.9, min(e, t + 2.6)), n, 1, 1, 0)); e = soyle(b, e + .1)
        else: kes.append((e + .02, n, 1, 0, sure(oku(b)) + .2)); e = soyle(b, e + .47)
        t = e + .05
    kes.append((t, len(sec) + 2, 0, 0, 0))
    son = soyle(D['kapanis'], t + .7) + 1.2 if genel else t + 2.8
    return kes, kon, son

def karistir(kes, kon, son, genel, patlama, y):
    n = int(son * R); rg = np.random.default_rng(5)
    f = lambda x, k, c: sosfilt(butter(2, c, k, fs=R, output='sos'), x)
    def ekle(b, x, at, g=1.):
        s = max(0, int(at * R)); k = min(len(x), n - s)
        if k > 0: b[s:s + k] += g * x[:k]
    mu, vo, fx = np.zeros(n), np.zeros(n), np.zeros(n); t1, t2 = kes[1][0], kes[-1][0]
    op = yukle('open')[int(4.9 * R):int(8.3 * R)]
    op = op * np.interp(np.arange(len(op)) / R, [0, .95, 1.15, max(1.2, t1 - .3), t1 + .3], [1, 1, .32, .28, 0] if genel else [1, 1, .9, .8, 0]); ekle(mu, op, 0, 1.15)
    h = yukle('haber'); h = np.tile(h[int(.4 * R):int(60.4 * R)], 2)[:int((t2 - t1 + .9) * R)]; t = np.arange(len(h)) / R
    ekle(mu, h * np.interp(t, [0, .6, t[-1] - .5, t[-1]], [0, 1, 1, 0]), t1 - .3, .62)
    e = yukle('end'); ekle(mu, e * np.interp(np.arange(len(e)) / R, [0, son - t2 - .9, son - t2], [1, 1, 0]), t2, .28 if genel else .75)
    for at, c in kon: ekle(vo, yukle(oku(c)), at, 1.25)
    def his(d, lo, hi): x = f(rg.normal(size=int(d * R)), 'band', [lo, hi]); return x * np.sin(np.linspace(0, np.pi, len(x))) ** 1.5
    for c in kes[1:]:
        if not c[3]: ekle(fx, his(.32, 400, 1400), c[0], .16); ekle(fx, his(.32, 600, 2200), c[0] + .45, .18)
    for b in patlama: ekle(fx, f(rg.normal(size=int(.1 * R)), 'band', [1500, 6000]), b, .07)
    fx += f(rg.normal(size=n), 'band', [1500, 6000]) * .0035
    z = f(f(mu + vo + fx, 'high', 75), 'low', 6500); z = np.tanh(z * 1.25) / 1.25 * np.interp(np.arange(n) / R, [0, son - .35, son], [1, 1, 0])
    wavfile.write(y, R, (np.clip(z, -1, 1) * 32767).astype('int16'))

def video_sayfasi(D, sec):
    s = (K / 'motor/sablon.html').read_text()
    yt = ''.join("@font-face{font-family:Jost;font-weight:%s;src:url(data:font/woff2;base64,%s);unicode-range:%s}" % (w, b64(K / f'yazitipi/jost-{a}-{w}-normal.woff2'), u)
                 for w in (500, 700) for a, u in (('latin', 'U+0000-00FF,U+2000-206F'), ('latin-ext', 'U+0100-02FF')))
    s = re.sub(r'<link rel="stylesheet"[^>]*>', '', s).replace('<style>', '<style>' + yt, 1)
    ay = dict(haberler=sec, zemin=ZEMIN, yazi=YAZI, ust=ustyazi(D['yil']))
    s = s.replace('/*VERI*/', f'const D={json_js(D)},VO=[],SES={{}};window.__ayar={json_js(ay)};')
    s = s.replace("if(ac)hiss(0,.005,.08,.05,.12,3500,.3)", 'window.__log.push(n)')
    return s.replace('/*VIDEO*/', (K / 'motor/video.js').read_text())

def cek(D, sec, genel, cik):
    from playwright.sync_api import sync_playwright
    cik = Path(cik); cik.mkdir(parents=True, exist_ok=True); kes, kon, son = zaman(D, sec, genel)
    (cik / '_s.html').write_text(video_sayfasi(D, sec)); hata = []
    with sync_playwright() as p:
        try: b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path=(glob.glob('/opt/pw-browsers/**/chrome', recursive=True) + glob.glob('/opt/pw-browsers/**/headless_shell', recursive=True) + glob.glob('/usr/bin/chrom*'))[0])
        g = b.new_page(viewport={'width': 800, 'height': 900}); g.on('pageerror', lambda e: hata.append(str(e)))
        g.add_init_script('window.__t=5000;performance.now=()=>window.__t;window.requestAnimationFrame=()=>0;window.__log=[]')
        g.goto((cik / '_s.html').as_uri()); g.wait_for_function('()=>!!window.__kare', polling=100, timeout=60000)
        g.evaluate("Promise.all(['700','500'].map(w=>document.fonts.load(w+' 40px Jost','HABERİŞĞ')))"); g.evaluate("new Promise(r=>setTimeout(r,2800))"); g.evaluate('__kur()')
        vf = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p']
        bor = [subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', *vf, str(cik / f'_{m}.mp4')], stdin=subprocess.PIPE) for m in 'rx']
        k = 0; cap = ''
        for n in range(int(son * FPS)):
            t = n / FPS; js = f'window.__t={5000 + t * 1000};'
            while k < len(kes) and kes[k][0] <= t + 1e-6: js += '__cut(%d,%d,%d,%f);' % tuple(kes[k][1:]); k += 1
            for at, c in kon:
                if at - .05 <= t: cap = c['yazi']
            if not genel and t >= kes[-1][0]: cap = ''
            for q, u in zip(bor, g.evaluate(js + f'__kare({json.dumps(cap)},{t})')): q.stdin.write(base64.b64decode(u.split(',')[1]))
        pat = [v - 5 for v in g.evaluate('__log')]
        u = g.evaluate(f"__kapak({1 if genel else 2},{json.dumps(D['acilis']['yazi'] if genel else kon[0][1]['yazi'])})")
        (cik / 'kapak.jpg').write_bytes(base64.b64decode(u[0].split(',')[1]))
        if genel:  # Instagram kaydırmalı gönderisi + tanıtım görseli
            H = {h['slug']: h for h in D['haberler']}
            kare = [(1, 0, D['acilis']['yazi'])] + [(n + 2, int(H[z]['tur'] in ('piyasa', 'hava')), H[z]['cumleler'][0]['yazi']) for n, z in enumerate(sec)] + [(len(sec) + 2, 0, 'Yorumlara yaz, sıradaki bültene alalım.')]
            for n, q in enumerate(kare, 1): (cik / f'gonderi-{n}.jpg').write_bytes(base64.b64decode(g.evaluate('__gonderi(%d,%d,%s)' % (q[0], q[1], json.dumps(q[2]))).split(',')[1]))
            (cik / 'tanitim.jpg').write_bytes(base64.b64decode(g.evaluate("__gonderi(0,0,'Bugünün haberleri, 1992 ekranında. Her sabah ve akşam.')").split(',')[1]))
        for q in bor: q.stdin.close(); q.wait()
        b.close()
    if hata: raise RuntimeError(hata[0])
    karistir(kes, kon, son, genel, pat, cik / '_a.wav')
    for m, ad in (('r', 'reels.mp4'), ('x', 'x.mp4')):
        ff('-i', cik / f'_{m}.mp4', '-i', cik / '_a.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8', '-ar', 48000, '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', cik / ad)
    for q in cik.glob('_*'): q.unlink()
    print(cik.name, round(son, 1), 'sn', *(f'{(cik / a).stat().st_size / 1e6:.1f}MB' for a in ('reels.mp4', 'x.mp4')), flush=True)

# ---------- metinler ----------
def metin(baslik, reels, xv, xm, kay=(), video=True):
    o = [f'# {baslik}\n']
    if video: o += ['## Reels açıklaması\n', f'```\n{reels}\n\n{NOT}\n```\n', '## X videosu metni\n', f'```\n{xv}\n```\n', f'İlk yanıt:\n\n```\n{NOT}\n```\n']
    o += ['## X metin gönderileri\n'] + [f'```\n{m}\n```\n' for m in xm]
    if kay: o += ['## Kaynaklar\n', '\n'.join(f'- [{a}]({u})' for a, u in kay)]
    return '\n'.join(o) + '\n'

def buffer_plani(D, cik):
    """Instagram taslaklarının tam listesi. Adresleri yayinla.py ekler."""
    H = {h['slug']: h for h in D['haberler']}; sira = {h['slug']: f"{i:02d}-{h['slug']}" for i, h in enumerate(D['haberler'], 1)}
    P = [dict(ad='genel', tur='reel', metin=f"{D['reels_genel']}\n\n{NOT}", dosyalar=[dict(yol='genel/reels.mp4', kapak_ms=1500)])]
    alt = [f"Eski televizyonda haber jeneriği, {D['tarih']}. {D['acilis']['yazi']}"] + [H[z]['cumleler'][0]['yazi'] for z in D['genel']] + [f"{D['kapanis']['baslik']}. {D['soru']}"]
    P.append(dict(ad='kaydirmali', tur='post', metin=f"{D['gonderi_genel']}\n\n{NOT}", dosyalar=[dict(yol=f'genel/gonderi-{n}.jpg', alt=a) for n, a in enumerate(alt, 1)]))
    for h in D['haberler']:
        if h.get('hassas'): continue
        k = zaman(D, [h['slug']], False)[0][2][0]  # ikinci yarının başladığı an
        t = k + 1.2 if h['tur'] == 'hava' else min(4.7, k - .15)
        P.append(dict(ad=h['slug'], tur='reel', metin=f"{h['reels']}\n\n{NOT}", dosyalar=[dict(yol=f"{sira[h['slug']]}/reels.mp4", kapak_ms=int(t * 1000))]))
    (cik / 'buffer.json').write_text(json.dumps(P, ensure_ascii=False, indent=1))

def main():
    a = argparse.ArgumentParser(); a.add_argument('veri'); a.add_argument('--denetle', action='store_true'); a.add_argument('--yalniz'); a = a.parse_args()
    D = json.loads(Path(a.veri).read_text()); h = denetle(D)
    if h: sys.exit('VERİ HATALI\n- ' + '\n- '.join(h))
    print('veri geçerli', flush=True)
    if a.denetle: return
    (ONB / 'pcm').mkdir(parents=True, exist_ok=True)
    for k in ('open', 'end', 'haber'):
        if not (ONB / f'pcm/{k}.wav').exists(): ff('-i', K / f'ses/{k}.mp3', '-ar', R, '-ac', 1, ONB / f'pcm/{k}.wav')
    cik = K / 'cikti' / D['id']; isler = []; hep = []
    sayfa_mi = a.yalniz in (None, 'sayfa')
    if sayfa_mi: sayfa(D, cik)
    for c in [D['acilis'], D['kapanis']] + [c for h in D['haberler'] for c in h['sosyal']]: oku(c)
    if a.yalniz in (None, 'genel'):
        isler.append((D, D['genel'], True, str(cik / 'genel')))
        (cik / 'genel').mkdir(parents=True, exist_ok=True)
    m = metin(f"Genel bülten, {D['tarih']} {D['baski']}", D['reels_genel'], D['x_video_genel'], D['x_genel']); hep.append(m)
    if a.yalniz in (None, 'genel'): (cik / 'genel/metin.md').write_text(m)
    for i, x in enumerate(D['haberler'], 1):
        k = cik / f"{i:02d}-{x['slug']}"; m = metin(x['baslik'], x['reels'], x['x_video'], x['x_metin'], x['kaynak'], not x.get('hassas')); hep.append(m)
        if a.yalniz in (None, x['slug']):
            k.mkdir(parents=True, exist_ok=True); (k / 'metin.md').write_text(m)
            if not x.get('hassas'): isler.append((D, [x['slug']], False, str(k)))
    buffer_plani(D, cik)
    if a.yalniz is None: (cik / 'metinler.md').write_text('\n---\n\n'.join(hep))
    with ProcessPoolExecutor(2) as h: [q.result() for q in [h.submit(cek, *i) for i in isler]]
    print('bitti:', cik)

if __name__ == '__main__': main()
