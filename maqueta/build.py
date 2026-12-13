#!/usr/bin/env python3
"""Maqueta 540x960 (9:16) del video de parapente.
Uso: python3 build.py   -> maqueta/maqueta_540p.mp4 + subs.ass + edl.json
Para el render final: cambiar SCALE a 2 (1080x1920) y MAQUETA=False (sin marcadores).
"""
import glob, json, os, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("WORK", "/tmp/claude-0/s/842344558787/scratchpad/work")
os.makedirs(WORK, exist_ok=True)
UP = "/mnt/user-data/uploads"
NARR = glob.glob(f"{UP}/b6d6aab0*/*")[0]
FL1 = glob.glob(f"{UP}/25500bd5*/*")[0]
FL2 = glob.glob(f"{UP}/2efc16b8*/*")[0]
TAKEOFF = glob.glob("/root/.claude/uploads/*/*clip_despegue.mp4")[0]
PHOTOS = {i: glob.glob(f"/tmp/claude-0/-home-user-Videos-master/*/images/{i}.jpg")[0] for i in range(1, 7)}
PHOTOS[8] = glob.glob("/tmp/claude-0/-home-user-Videos-master/*/images/8.jpg")[0]
NEWVID = glob.glob("/mnt/user-data/uploads/d80a9278*/*")[0]
TR = json.load(open("/tmp/claude-0/s/842344558787/scratchpad/tr.json"))
FPS = 30
SCALE = int(os.environ.get("SCALE", "1"))      # 1 = maqueta 540x960 | 2 = render final 1080x1920
Wd, Hd = 540 * SCALE, 960 * SCALE
MAQUETA = SCALE == 1
CRF = 24 if SCALE == 1 else 16
LUFS = -16 if SCALE == 1 else -14
FONT = "/root/.fonts/Poppins-ExtraBold.ttf"      # Poppins (linea grafica Master Flores)
FONT_M = "/root/.fonts/Poppins-Medium.ttf"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        print(" ".join(map(str, cmd))[:400]); print(r.stderr[-1500:]); sys.exit(1)
    return r


def ff(*a):
    return run(["ffmpeg", "-v", "error", "-y", *map(str, a)])


# ------------------------------------------------------------------ palabras
WORDS = []
for s in TR:
    for w, a, b in s["w"]:
        WORDS.append(dict(t=w.strip(), s=a, e=b))
FIX = {"Felix": "Félix", "Parapente": "parapente", "Parapente.": "parapente."}


def wfind(t):
    return min(range(len(WORDS)), key=lambda i: abs(WORDS[i]["s"] - t))


# ------------------------------------------------------------------ guion (EDL)
# cada escena = cortes de voz (palabra inicial, palabra final) + visuales
# visual: (tipo, param, dur|None)  tipo: talk | f1 | f2 | photo | map
SCENES = [
    dict(n="Gancho", cuts=[(4.42, 7.16)], vis=[("tk", 12.4, None)],
         sfx=[("heart", 0.05), ("heart", 0.82), ("heart", 1.52), ("heart", 2.14), ("heart", 2.7), ("whoosh", "end-0.15")]),
    dict(n="Mapa", cuts=[(10.34, 13.84)], lead=0.25, tail=0.15, vis=[("map", 0, None)],
         sfx=[("whoosh", -0.12), ("tick", 0.3), ("hit", 3.1)]),
    dict(n="Nublado/espera", cuts=[(16.28, 21.7), (23.04, 29.74)],
         vis=[("nv", 20.0, 6.2), ("talk", 0, 3.0), ("photo", 8, None)],
         sfx=[("whoosh", 6.15), ("whoosh", 9.1), ("click", 9.2)]),
    dict(n="Miedo a las alturas", cuts=[(34.18, 41.64)], vis=[("talk", 0, None)], sfx=[]),
    dict(n="Corrida al vacio", cuts=[(51.66, 55.48), (58.3, 65.22)],
         vis=[("tk", 5.0, None)],
         sfx=[("whoosh", -0.1), ("riser", "end-2.4")]),
    dict(n="Ya en el aire", cuts=[(79.14, 81.84)], vis=[("tk", 21.0, None)],
         sfx=[("hit", 0.0), ("whoosh", -0.1)]),
    dict(n="Disfrutar", cuts=[(86.2, 92.7), (94.2, 96.52)],
         vis=[("f1", 14, 3.2), ("photo", 5, 2.4), ("f2", 8, None)],
         sfx=[("whoosh", 3.15), ("click", 3.2), ("whoosh", 5.55)]),
    dict(n="Miedo y felicidad", cuts=[(121.02, 124.46), (126.22, 128.8)],
         vis=[("f2", 30, 3.6), ("photo", 3, None)],
         sfx=[("whoosh", -0.05), ("whoosh", 3.55), ("click", 3.6)]),
    dict(n="Aterrizar / orgullo", cuts=[(141.66, 145.3), (148.52, 157.68)],
         vis=[("talk", 0, None)], sfx=[]),
    dict(n="Desde el amor", cuts=[(166.52, 171.96), (177.6, 189.1)],
         vis=[("talk", 0, 5.6), ("f1", 50, 5.6), ("f2", 38, None)],
         sfx=[("whoosh", 5.55), ("whoosh", 11.15)]),
    dict(n="Cierre", cuts=[(205.74, 218.7)],
         vis=[("talk", 0, None)], sfx=[]),
]
WIND = [(5, 7), (10, 10)]  # (escena inicial, final) -> cama de viento (indices)

# ------------------------------------------------------------------ cortes
t = 0.0
# ---- deteccion de voz sobre la senal (VAD): los cortes caen en el SILENCIO, nunca dentro de una palabra
wav = f"{WORK}/narr48.wav"
if not os.path.exists(wav):
    ff("-i", NARR, "-vn", "-ac", 1, "-ar", 48000, wav)
_w = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                                  capture_output=True).stdout, dtype=np.float32)
_n = len(_w) // 480
_db = 20 * np.log10(np.sqrt((_w[:_n * 480].reshape(_n, 480) ** 2).mean(1)) + 1e-9)
_sp = _db > -52.0                                     # voz > -52 dB (el piso del audio ronda -75 dB)
def _runs(mask):
    out, i = [], 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]: j += 1
            out.append([i / 100, j / 100]); i = j
        else: i += 1
    return out
SPK = _runs(_sp)
_m = []                                               # unir micro-huecos (<70 ms: consonantes oclusivas) y quitar chasquidos (<50 ms)
for r in SPK:
    if _m and r[0] - _m[-1][1] < 0.07: _m[-1][1] = r[1]
    else: _m.append(r[:])
SPK = [r for r in _m if r[1] - r[0] >= 0.05]
SILMIN, SILKEEP = 0.34, 0.24      # pausas >= 0.34 s se acortan a 0.24 s (cortando en el centro del silencio)
PAD_IN, PAD_OUT = 0.10, 0.16
def est_end(w):
    return min(w["e"], w["s"] + 0.45 + 0.07 * len(w["t"]))
def make_cuts(a, b):
    ia, ib = wfind(a), wfind(b)
    wb = WORDS[ib]
    run = next((r for r in SPK if r[1] > a - 0.02), None)
    s0 = (a - 0.08) if (run is None or run[0] < a - 0.15) else run[0]
    e_est = est_end(wb)
    cand = [r for r in SPK if r[0] <= e_est + 0.05 and r[1] > wb["s"] - 0.1]
    r2 = cand[-1] if cand else None
    e0 = e_est if (r2 is None or r2[1] > e_est + 0.5) else r2[1]
    src0, src1 = s0 - PAD_IN, e0 + PAD_OUT
    # no invadir la voz vecina
    prev = [r for r in SPK if r[1] <= s0 + 0.01]
    if prev: src0 = max(src0, (prev[-1][1] + s0) / 2)
    nxt = [r for r in SPK if r[0] >= e0 - 0.01]
    if nxt: src1 = min(src1, (e0 + nxt[0][0]) / 2) if nxt[0][0] > e0 else src1
    # acortar silencios internos largos
    pts, cur = [], src0
    for (g0, g1) in zip([r[1] for r in SPK[:-1]], [r[0] for r in SPK[1:]]):
        if g1 - g0 >= SILMIN and g0 > src0 + 0.05 and g1 < src1 - 0.05:
            pts.append((g0 + SILKEEP / 2, g1 - SILKEEP / 2))
    out = []
    for (c0, c1) in pts:
        out.append((cur, c0)); cur = c1
    out.append((cur, src1))
    words = [w for w in WORDS[ia:ib + 1]]
    return out, words
for sc in SCENES:
    cuts = []
    tt = float(sc.get("lead", 0))
    for a, b in sc["cuts"]:
        subs, words = make_cuts(a, b)
        base = len(cuts)
        for (c0, c1) in subs:
            cuts.append(dict(src0=c0, src1=c1, d=c1 - c0, t0=tt, words=[])); tt += c1 - c0
        for w in words:                                 # cada palabra va al sub-corte mas cercano
            k = min(range(base, len(cuts)), key=lambda q: 0 if cuts[q]["src0"] - 0.05 <= w["s"] <= cuts[q]["src1"] else min(abs(w["s"] - cuts[q]["src0"]), abs(w["s"] - cuts[q]["src1"])))
            cuts[k]["words"].append(w)
    tt += float(sc.get("tail", 0))
    sc["cutl"], sc["D"], sc["T0"] = cuts, tt, t
    t += tt
TOTAL = t
# rejilla de cuadros
for sc in SCENES:
    sc["F0"] = round(sc["T0"] * FPS)
for i, sc in enumerate(SCENES):
    sc["F1"] = SCENES[i + 1]["F0"] if i + 1 < len(SCENES) else round(TOTAL * FPS)
NF = SCENES[-1]["F1"]
print(f"duracion total ~ {TOTAL:.1f}s ({NF} cuadros)")


def to_out(i, src):
    sc = SCENES[i]
    for c in sc["cutl"]:
        if c["src0"] - 1e-6 <= src <= c["src1"] + 1e-6:
            return sc["T0"] + c["t0"] + (src - c["src0"])
    return None


# ------------------------------------------------------------------ proxies
def proxy_talk():
    out = f"{WORK}/talk.mp4"
    if os.path.exists(out): return out
    fc = f"scale={Wd}:{Hd}:flags=lanczos,setsar=1"
    ff("-i", NARR, "-vf", fc, "-r", FPS, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
       "-g", 15, "-pix_fmt", "yuv420p", out)
    return out


def proxy_flight(src, name):
    out = f"{WORK}/{name}.mp4"
    if os.path.exists(out): return out
    fc = f"crop=608:1080:656:0,scale={Wd}:{Hd}:flags=lanczos,setsar=1"
    ff("-i", src, "-vf", fc, "-r", FPS, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
       "-g", 15, "-pix_fmt", "yuv420p", out)
    return out


def proxy_takeoff():
    out = f"{WORK}/tk.mp4"
    if os.path.exists(out): return out
    fc = f"crop=536:952:802:0,scale={Wd}:{Hd}:flags=lanczos,setsar=1"
    ff("-i", TAKEOFF, "-vf", fc, "-r", FPS, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
       "-g", 15, "-pix_fmt", "yuv420p", out)
    return out


def proxy_nv():
    out = f"{WORK}/nv.mp4"
    if os.path.exists(out): return out
    ff("-i", NEWVID, "-vf", f"scale={Wd}:{Hd}:flags=lanczos,setsar=1", "-r", FPS, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
       "-g", 15, "-pix_fmt", "yuv420p", out)
    return out


def sh(c):
    return subprocess.Popen(c)


import concurrent.futures as cf
with cf.ThreadPoolExecutor(3) as ex:
    fs = [ex.submit(proxy_talk), ex.submit(proxy_flight, FL1, "f1"), ex.submit(proxy_flight, FL2, "f2"), ex.submit(proxy_takeoff), ex.submit(proxy_nv)]
    PT, P1, P2, PTK, PNV = [f.result() for f in fs]
PF = {"f1": P1, "f2": P2, "tk": PTK, "nv": PNV}

# ------------------------------------------------------------------ mapa animado
FB = lambda s: ImageFont.truetype(FONT, s)


def map_bg():
    rng = np.random.default_rng(7)
    H, Wd_ = 1920, 1080
    y, x = np.mgrid[0:H, 0:Wd_].astype(np.float32)
    f = np.zeros((H, Wd_), np.float32)
    for _ in range(9):
        k = rng.uniform(0.004, 0.012); th = rng.uniform(0, 6.28); ph = rng.uniform(0, 6.28)
        f += rng.uniform(0.5, 1.0) * np.sin(k * (x * math.cos(th) + y * math.sin(th)) + ph)
    lv = (f * 1.6) % 1.0
    line = np.clip(1 - np.abs(lv - 0.5) / 0.018, 0, 1)
    # valle: banda diagonal clara
    dist = np.abs((x * 0.55 + y * 0.83) - 1150) / 260
    valley = np.exp(-dist ** 2)
    base = np.zeros((H, Wd_, 3), np.float32)
    g = (y / H)[..., None]
    base[:] = np.array([9, 48, 112]) * (1 - g) + np.array([5, 36, 88]) * g
    base += valley[..., None] * np.array([4, 14, 22])
    base += line[..., None] * np.array([70, 120, 200]) * 0.22
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    pass
    im = Image.alpha_composite(im, ov).convert("RGB")
    return im


def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def make_map_vec(nframes, out):
    bg = map_bg()
    M, C, P = (760, 1250), (700, 800), (300, 420)   # Medellin, control, San Felix (x2 coords)
    pill_t = 0.5
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                             "-r", str(FPS), "-i", "-", "-vf", f"scale={Wd}:{Hd}:flags=lanczos", "-an", "-c:v", "libx264",
                             "-preset", "ultrafast", "-crf", str(CRF), "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    for fi in range(nframes):
        u = fi / max(nframes - 1, 1)
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        # titulo
        a_t = min(1, u * 6)
        d.text((60, 150), "ANTIOQUIA · COLOMBIA", font=ImageFont.truetype(FONT_M, 38), fill=(255, 255, 255, int(200 * a_t)))
        # Medellin
        a_m = min(1, u * 5)
        d.ellipse((M[0] - 22, M[1] - 22, M[0] + 22, M[1] + 22), fill=(255, 255, 255, int(255 * a_m)))
        d.ellipse((M[0] - 44, M[1] - 44, M[0] + 44, M[1] + 44), outline=(255, 255, 255, int(120 * a_m)), width=5)
        d.text((M[0] - 130, M[1] + 60), "MEDELLÍN", font=FB(56), fill=(255, 255, 255, int(255 * a_m)))
        # ruta
        pr = np.clip((u - 0.12) / 0.66, 0, 1)
        pr = pr * pr * (3 - 2 * pr)
        n = int(80 * pr)
        pts = [bez(M, C, P, k / 80) for k in range(n + 1)]
        if len(pts) > 1:
            d.line(pts, fill=(39, 252, 170, 40), width=18, joint="curve")
            d.line(pts, fill=(255, 255, 255, 235), width=6, joint="curve")
            d.ellipse((pts[-1][0] - 17, pts[-1][1] - 17, pts[-1][0] + 17, pts[-1][1] + 17), fill=(255, 255, 255, 255))
        # pill ~1 h
        if pr > pill_t:
            q = bez(M, C, P, pill_t)
            al = int(255 * min(1, (pr - pill_t) * 6))
            d.rounded_rectangle((q[0] + 40, q[1] - 40, q[0] + 250, q[1] + 36), 38, fill=(25, 78, 142, int(0.95 * al)),
                                outline=(39, 252, 170, al), width=4)
            d.text((q[0] + 64, q[1] - 26), "≈ 1 hora", font=FB(42), fill=(255, 255, 255, al))
        # San Felix: pin + parapente
        if u > 0.74:
            k = min(1, (u - 0.74) / 0.12)
            bounce = abs(math.sin(k * 3.1416 * 1.5)) * (1 - k) * 90
            py = P[1] - bounce
            d.polygon([(P[0] - 24, py - 52), (P[0] + 24, py - 52), (P[0], py)], fill=(32, 225, 158, 255))
            d.ellipse((P[0] - 36, py - 100, P[0] + 36, py - 28), fill=(32, 225, 158, 255))
            d.ellipse((P[0] - 14, py - 78, P[0] + 14, py - 50), fill=(255, 255, 255, 255))
            if k >= 1:
                al = int(255 * min(1, (u - 0.86) * 8))
                d.text((P[0] - 150, P[1] + 38), "SAN FÉLIX", font=FB(56), fill=(255, 255, 255, al))
                cx, cy = P[0] + 40, P[1] - 250 + math.sin(fi / 6) * 8
                d.pieslice((cx - 110, cy - 70, cx + 110, cy + 70), 180, 360, fill=(39, 252, 170, al))
                d.line([(cx - 105, cy), (cx, cy + 100), (cx + 105, cy)], fill=(255, 255, 255, int(al * 0.6)), width=3)
                d.ellipse((cx - 9, cy + 96, cx + 9, cy + 114), fill=(255, 255, 255, al))
        proc.stdin.write(im.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()


MAP_IMG = os.path.join(HERE, "assets", "mapa.png")


def make_map_img(nframes, out):
    """Anima la captura de Google Maps: zoom suave hacia el pin + etiquetas minimalistas."""
    from PIL import ImageEnhance
    src = Image.open(MAP_IMG).convert("RGB")
    SW, SH = src.size
    k = SW / 1917.0
    px0, py0, px1, py1 = [v * k for v in (650, 103, 1917, 1076)]      # panel del mapa (sin barra lateral)
    pin = (1155 * k, 648 * k)
    ph = py1 - py0
    navy = Image.new("RGB", (1080, 1920), (5, 40, 100))
    f_m = ImageFont.truetype(FONT_M, 40); f_b = ImageFont.truetype(FONT, 54)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                             "-r", str(FPS), "-i", "-", "-vf", f"scale={Wd}:{Hd}:flags=lanczos", "-an", "-c:v", "libx264",
                             "-preset", "ultrafast", "-crf", str(CRF), "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(nframes):
        u = fi / max(nframes - 1, 1); e = u * u * (3 - 2 * u)
        z = 1.0 + 1.0 * e
        wh = ph / z; ww = wh * 9 / 16
        cx = (1010 + (1155 - 1010) * e) * k; cy = (589 + (648 - 589) * e) * k
        cx = min(max(cx, px0 + ww / 2), px1 - ww / 2); cy = min(max(cy, py0 + wh / 2), py1 - wh / 2)
        box = (cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2)
        im = src.crop(tuple(int(v) for v in box)).resize((1080, 1920), Image.LANCZOS)
        im = Image.blend(ImageEnhance.Color(im).enhance(0.75), navy, 0.16)
        d = ImageDraw.Draw(im, "RGBA")
        ox, oy = (pin[0] - box[0]) / ww * 1080, (pin[1] - box[1]) / wh * 1920
        ph_ = (fi % 30) / 30
        d.ellipse((ox - 30 - 70 * ph_, oy - 30 - 70 * ph_, ox + 30 + 70 * ph_, oy + 30 + 70 * ph_),
                  outline=(255, 255, 255, int(220 * (1 - ph_))), width=5)
        d.ellipse((ox - 15, oy - 15, ox + 15, oy + 15), fill=(255, 255, 255, 255), outline=(32, 225, 158, 255), width=6)
        al = int(255 * min(1, max(0, (u - 0.35) / 0.25)))
        if al:
            d.rounded_rectangle((60, 300, 700, 470), 28, fill=(5, 57, 140, int(0.92 * al)))
            d.text((92, 322), "SAN FÉLIX · BELLO", font=f_b, fill=(255, 255, 255, al))
            d.text((92, 396), "a ~1 h de Medellín", font=f_m, fill=(255, 255, 255, int(al * 0.85)))
        proc.stdin.write(im.tobytes())
    proc.stdin.close(); proc.wait()


SAT_IMG = os.path.join(HERE, "assets", "mapa_satelital.png")


def make_map_sat(nframes, out):
    """Vuelo cinematografico sobre la captura satelital: Medellin -> San Felix (pin)."""
    from PIL import ImageEnhance
    import cv2
    bgr = cv2.cvtColor(np.array(Image.open(SAT_IMG).convert("RGB")), cv2.COLOR_RGB2BGR)
    mask = np.zeros(bgr.shape[:2], np.uint8)
    cv2.circle(mask, (1155, 511), 27, 255, -1)                      # quitar el marcador rojo de Google
    bgr = cv2.inpaint(bgr, mask, 7, cv2.INPAINT_TELEA)
    src = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    SW, SH = src.size
    PY0, PY1 = 235, 1030                         # zona limpia (sin botones ni logo de Google)
    M = (1190.0, 650.0)                          # Medellin
    P = (1155.0, 511.0)                          # pin San Felix
    route = [M, (1204, 612), (1214, 574), (1224, 542), (1200, 526), (1172, 516), P]
    # polilinea suave (Catmull-Rom)
    def cr(p0, p1, p2, p3, t):
        return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t
                            + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in (0, 1))
    ext = [route[0]] + route + [route[-1]]
    path = []
    for i in range(1, len(ext) - 2):
        for j in range(24):
            path.append(cr(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], j / 24))
    path.append(P)
    K = [(0.00, 1190, 632, 795), (0.30, 1195, 600, 640), (0.72, 1176, 545, 450), (1.00, 1157, 526, 360)]
    sm = lambda x: x * x * (3 - 2 * x)

    def cam(u):
        for a, b in zip(K, K[1:]):
            if a[0] <= u <= b[0]:
                e = sm((u - a[0]) / (b[0] - a[0]))
                return tuple(a[i] + (b[i] - a[i]) * e for i in (1, 2, 3))
        return K[-1][1:]
    # vineta
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    r = np.sqrt(((xx - 540) / 540) ** 2 + ((yy - 960) / 960) ** 2)
    va = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 175
    vig = Image.fromarray(np.dstack([np.zeros((1920, 1080, 3), np.uint8), va.astype(np.uint8)]), "RGBA")
    f_h = ImageFont.truetype(FONT_M, 34); f_b = ImageFont.truetype(FONT, 78); f_m = ImageFont.truetype(FONT_M, 40)
    f_s = ImageFont.truetype(FONT_M, 30)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                             "-r", str(FPS), "-i", "-", "-vf", f"scale={Wd}:{Hd}:flags=lanczos", "-an", "-c:v", "libx264",
                             "-preset", "ultrafast", "-crf", str(CRF), "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(nframes):
        u = fi / max(nframes - 1, 1)
        cx, cy, wh = cam(u); ww = wh * 9 / 16
        cx = min(max(cx, ww / 2), SW - ww / 2); cy = min(max(cy, PY0 + wh / 2), PY1 - wh / 2)
        box = (cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2)
        im = src.crop(tuple(int(round(v)) for v in box)).resize((1080, 1920), Image.BICUBIC)
        im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=70, threshold=2))
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.92)).enhance(1.14)
        im = Image.blend(im, Image.new("RGB", im.size, (4, 30, 70)), 0.10).convert("RGBA")
        im = Image.alpha_composite(im, vig)
        proj = lambda p: ((p[0] - box[0]) / ww * 1080, (p[1] - box[1]) / wh * 1920)
        d = ImageDraw.Draw(im, "RGBA")
        # HUD superior
        ha = int(255 * min(1, max(0, (u - 0.04) / 0.12)))
        if ha:
            d.text((72, 176), "MEDELLÍN  —  SAN FÉLIX", font=f_h, fill=(255, 255, 255, ha))
            d.line([(72, 232), (72 + 330 * min(1, u * 5), 232)], fill=(255, 255, 255, int(ha * .8)), width=3)
            ka = int(255 * min(1, max(0, (u - 0.30) / 0.15)))
            if ka: d.text((72, 250), "≈ 10 km · ≈ 1 h en carro", font=f_s, fill=(255, 255, 255, int(ka * .85)))
        # Medellin
        mx, my = proj(M)
        ma = int(255 * min(1, max(0, (u - 0.06) / 0.10)))
        rr = 22 + 10 * math.sin(fi / 5)
        d.ellipse((mx - rr, my - rr, mx + rr, my + rr), outline=(255, 255, 255, int(ma * .6)), width=4)
        d.ellipse((mx - 10, my - 10, mx + 10, my + 10), fill=(255, 255, 255, ma))
        # ruta
        p = sm(min(1, max(0, (u - 0.18) / 0.54)))
        n = int(len(path) * p)
        if n > 1:
            pts = [proj(q) for q in path[:n + 1]]
            d.line(pts, fill=(255, 255, 255, 55), width=18, joint="curve")
            d.line(pts, fill=(255, 255, 255, 255), width=5, joint="curve")
            hx, hy = pts[-1]
            d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill=(255, 255, 255, 255))
            d.ellipse((hx - 34, hy - 34, hx + 34, hy + 34), outline=(255, 255, 255, 120), width=3)
        # pin San Felix
        if u > 0.70:
            k_ = min(1, (u - 0.70) / 0.12)
            ox, oy = proj(P)
            bounce = abs(math.sin(k_ * 3.1416 * 1.5)) * (1 - k_) * 120
            ph_ = ((fi) % 36) / 36
            d.ellipse((ox - 40 - 90 * ph_, oy - 40 - 90 * ph_, ox + 40 + 90 * ph_, oy + 40 + 90 * ph_),
                      outline=(255, 255, 255, int(200 * (1 - ph_))), width=4)
            d.ellipse((ox - 18, oy - 18 - bounce, ox + 18, oy + 18 - bounce), fill=(32, 225, 158, 255),
                      outline=(255, 255, 255, 255), width=5)
            la = int(255 * min(1, max(0, (u - 0.80) / 0.14)))
            if la:
                d.text((72, 1010), "SAN FÉLIX", font=f_b, fill=(255, 255, 255, la))
                d.text((76, 1108), "Bello · Antioquia", font=f_m, fill=(255, 255, 255, int(la * .85)))
                d.text((76, 1160), "6.333° N  75.607° O", font=f_s, fill=(255, 255, 255, int(la * .6)))
        proc.stdin.write(im.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()


from mapanim import make_map_sat   # animacion 2.5D propia (mapanim.py)


def make_map(nframes, out):
    if os.path.exists(SAT_IMG): return make_map_sat(nframes, out)
    (make_map_img if os.path.exists(MAP_IMG) else make_map_vec)(nframes, out)


# ------------------------------------------------------------------ clips visuales
def enc_args():
    return ["-r", FPS, "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", CRF, "-pix_fmt", "yuv420p"]


def clip_video(src, start, nf, out, flash=False):
    vf = "fade=t=in:st=0:d=0.12:color=white" if flash else "null"
    ff("-ss", f"{start:.3f}", "-i", src, "-vf", vf, "-frames:v", nf, *enc_args(), out)


def clip_photo(n, nf, out):
    vf = (f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
          f"zoompan=z='1+0.10*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nf}:s={Wd}x{Hd}:fps={FPS},"
          f"fade=t=in:st=0:d=0.12:color=white,setsar=1")
    ff("-i", PHOTOS[n], "-vf", vf, "-frames:v", nf, *enc_args(), out)


DOWN = [(17.8, 23.0), (205.3, 214.9)]   # segundos fuente: lees mirando abajo
FILL = [("f1", 8), ("photo", 2), ("f2", 12), ("f1", 30), ("photo", 5), ("f2", 44), ("f1", 62), ("photo", 1),
        ("f2", 20), ("f1", 74), ("photo", 3), ("f2", 36)]
fill_i = 0
pieces, MARK = [], []     # MARK: (t0, t1, texto)
sfx_ev = []
for i, sc in enumerate(SCENES):
    items, cum = [], 0
    nfs = sc["F1"] - sc["F0"]
    fixed = 0
    for k, (kind, p, dur) in enumerate(sc["vis"]):
        if dur is None:
            f_end = nfs
        else:
            fixed += dur
            f_end = min(nfs, round(fixed * FPS))
        items.append((kind, p, cum, f_end))
        cum = f_end
    for (kind, p, a, b) in items:
        if b <= a: continue
        ta, tb = sc["T0"] + a / FPS, sc["T0"] + b / FPS
        label = f"E{i+1} {sc['n']} · " + {"talk": "TÚ A CÁMARA", "f1": f"VUELO 1 @{p}s", "f2": f"VUELO 2 @{p}s", "tk": f"DESPEGUE @{p}s", "nv": f"VIDEO NUEVO @{p}s",
                                          "photo": f"FOTO {p}", "map": "MAPA ANIMADO"}[kind]
        if kind != "talk":
            MARK.append([ta, tb, label])
        if kind == "talk":
            bounds = [round(c["t0"] * FPS) for c in sc["cutl"]] + [nfs]
            for ci, c in enumerate(sc["cutl"]):
                f = max(bounds[ci], a); f_cut_end = min(bounds[ci + 1], b)
                if f_cut_end <= f: continue
                src_a = c["src0"] + (f / FPS - c["t0"])
                src_b = src_a + (f_cut_end - f) / FPS
                pts = sorted({src_a, src_b} | {x for iv in DOWN for x in iv if src_a < x < src_b})
                fb = [f] + [f + round((x - src_a) * FPS) for x in pts[1:-1]] + [f_cut_end]
                for q in range(len(pts) - 1):
                    fa_, fe_ = fb[q], fb[q + 1]
                    nf = fe_ - fa_
                    if nf <= 0: continue
                    mid = (pts[q] + pts[q + 1]) / 2
                    down = any(l <= mid < r for l, r in DOWN)
                    out = f"{WORK}/p_{len(pieces):03d}.mp4"
                    t_a, t_b = sc["T0"] + fa_ / FPS, sc["T0"] + fe_ / FPS
                    if down:
                        fk, fp = FILL[fill_i % len(FILL)]; fill_i += 1
                        if fk == "photo": clip_photo(fp, nf, out)
                        else: clip_video(PF[fk], fp, nf, out, flash=True)
                        MARK.append([t_a, t_b, f"E{i+1} {sc['n']} · B-ROLL (leías hacia abajo)"])
                        if nf >= 24: sfx_ev.append(("whoosh", t_a - 0.05))
                    else:
                        clip_video(PT, pts[q], nf, out)
                        MARK.append([t_a, t_b, label])
                    pieces.append(out)
        elif kind in ("f1", "f2", "tk", "nv"):
            out = f"{WORK}/p_{len(pieces):03d}.mp4"
            clip_video(PF[kind], p, b - a, out, flash=(a > 0))
            pieces.append(out)
        elif kind == "photo":
            out = f"{WORK}/p_{len(pieces):03d}.mp4"
            clip_photo(p, b - a, out)
            pieces.append(out)
        elif kind == "map":
            out = f"{WORK}/p_{len(pieces):03d}.mp4"
            make_map(b - a, out)
            pieces.append(out)
    for kind, off in sc["sfx"]:
        if isinstance(off, str):
            off = sc["D"] + float(off.split("end")[1])
        sfx_ev.append((kind, sc["T0"] + off))

with open(f"{WORK}/list.txt", "w") as f:
    for p in pieces: f.write(f"file '{p}'\n")
ff("-f", "concat", "-safe", 0, "-i", f"{WORK}/list.txt", "-c", "copy", f"{WORK}/video_raw.mp4")

# ------------------------------------------------------------------ voz
wav = f"{WORK}/narr48.wav"
if not os.path.exists(wav):
    ff("-i", NARR, "-vn", "-ac", 1, "-ar", 48000, wav)
parts, labels = [], []
k = 0
def sil(d):
    global k
    parts.append(f"anullsrc=r=48000:cl=mono,atrim=duration={d:.3f},asetpts=PTS-STARTPTS[v{k}]")
    labels.append(f"[v{k}]"); k += 1
for sc in SCENES:
    if sc.get("lead"): sil(sc["lead"])
    for c in sc["cutl"]:
        parts.append(f"[0:a]atrim=start={c['src0']:.3f}:end={c['src1']:.3f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.012,afade=t=out:st={c['d']-0.025:.3f}:d=0.025[v{k}]")
        labels.append(f"[v{k}]"); k += 1
    if sc.get("tail"): sil(sc["tail"])
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={k}:v=0:a=1," \
     "highpass=f=85,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3," \
     f"loudnorm=I={LUFS}:TP=-1.5:LRA=9,atrim=start=0.026,asetpts=PTS-STARTPTS[out]"
ff("-i", wav, "-filter_complex", fc, "-map", "[out]", "-ar", 48000, f"{WORK}/voice.wav")

# ------------------------------------------------------------------ SFX (sinteticos, marcadores de lugar)
SF = {}
def synth(name, lavfi, af, gain):
    out = f"{WORK}/sfx_{name}.wav"
    ff("-f", "lavfi", "-i", lavfi, "-af", af, "-ar", 48000, "-ac", 1, out)
    SF[name] = (out, gain)
synth("click", "anoisesrc=d=0.09:c=white:a=0.9:r=48000", "highpass=f=1800,afade=t=out:st=0.012:d=0.07,volume=1.0", 0.55)
synth("whoosh", "anoisesrc=d=0.7:c=pink:a=0.9:r=48000", "highpass=f=250,lowpass=f=3800,afade=t=in:st=0:d=0.32,afade=t=out:st=0.32:d=0.38", 0.40)
synth("hit", "sine=f=52:d=0.7:r=48000", "afade=t=out:st=0.04:d=0.65,volume=3.0,alimiter=limit=0.9", 0.80)
synth("heart", "sine=f=58:d=0.5:r=48000", "afade=t=out:st=0.0:d=0.5,volume=0", 0.0)
import subprocess as _sp
_sp.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=60:d=0.16:r=48000", "-f", "lavfi", "-i", "sine=f=118:d=0.16:r=48000",
         "-f", "lavfi", "-i", "sine=f=52:d=0.18:r=48000", "-f", "lavfi", "-i", "sine=f=104:d=0.18:r=48000", "-filter_complex",
         "[0:a]afade=t=out:st=0.01:d=0.15,volume=1.0[a];[1:a]afade=t=out:st=0.0:d=0.12,volume=0.45[b];"
         "[2:a]afade=t=out:st=0.01:d=0.17,volume=0.8,adelay=190|190[c];[3:a]afade=t=out:st=0.0:d=0.14,volume=0.36,adelay=190|190[d];"
         "[a][b][c][d]amix=inputs=4:normalize=0,apad=whole_dur=0.55,atrim=0:0.55,alimiter=limit=0.95", "-ar", "48000", "-ac", "1",
         f"{WORK}/sfx_heart.wav"], check=True)
SF["heart"] = (f"{WORK}/sfx_heart.wav", 1.0)
synth("tick", "sine=f=1500:d=0.07:r=48000", "afade=t=out:st=0.005:d=0.06", 0.22)
synth("riser", "anoisesrc=d=2.4:c=white:a=0.8:r=48000", "highpass=f=700,volume='pow(t/2.4,2.2)':eval=frame,afade=t=out:st=2.3:d=0.1", 0.38)
wind_ranges = []
for (a, b) in WIND:
    a_t = SCENES[a]["T0"]; b_t = SCENES[b]["T0"] + SCENES[b]["D"] if b != 10 else SCENES[b]["T0"] + 11.2
    if b == 10: a_t = SCENES[a]["T0"] + 5.4
    wind_ranges.append((a_t, b_t))
inputs = ["-i", f"{WORK}/voice.wav"]
fcs, mix = ["[0:a]volume=1.0[m0]"], ["[m0]"]
idx = 1
for kind, tt in sfx_ev:
    path, g = SF[kind]
    ms = max(0, int((tt - (0.05 if kind in ("click", "hit") else 0)) * 1000))
    if kind == "riser": ms = max(0, int(tt * 1000))
    inputs += ["-i", path]
    fcs.append(f"[{idx}:a]volume={g},adelay={ms}|{ms}[m{idx}]"); mix.append(f"[m{idx}]"); idx += 1
for (a_t, b_t) in wind_ranges:
    d = b_t - a_t
    inputs += ["-f", "lavfi", "-t", f"{d:.2f}", "-i", "anoisesrc=c=brown:a=0.5:r=48000"]
    ms = int(a_t * 1000)
    fcs.append(f"[{idx}:a]lowpass=f=700,highpass=f=60,volume=0.35,afade=t=in:d=0.6,afade=t=out:st={d-0.9:.2f}:d=0.9,"
               f"adelay={ms}|{ms}[m{idx}]"); mix.append(f"[m{idx}]"); idx += 1
fcs.append("".join(mix) + f"amix=inputs={idx}:normalize=0:dropout_transition=0,alimiter=limit=0.95,"
           f"apad=whole_dur={NF/FPS:.3f},atrim=0:{NF/FPS:.3f}[mixout]")
ff(*inputs, "-filter_complex", ";".join(fcs), "-map", "[mixout]", "-ar", 48000, f"{WORK}/mix.wav")

# ------------------------------------------------------------------ subtitulos (ASS, palabra por palabra)
def ass_time(t):
    t = max(t, 0)
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Sub,Poppins ExtraBold,40,&H00FFFFFF,&H00D9C9BC,&H00402008,&H70000000,0,0,0,0,100,100,0,0,1,4,1,2,62,62,250,1
Style: Mk,Poppins Medium,12,&H00FFFFFF,&H00FFFFFF,&H00402008,&HC8000000,0,0,0,0,100,100,0,0,3,2,0,7,8,8,10,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
lines = []
for i, sc in enumerate(SCENES):
    for c in sc["cutl"]:
        ws = c["words"]
        chunks, cur = [], []
        for w in ws:
            trial = " ".join(FIX.get(x["t"], x["t"]) for x in cur + [w])
            if cur and len(trial) > 15:
                chunks.append(cur); cur = []
            cur.append(w)
            if len(cur) >= 3 or w["t"].endswith((",", ".", "?", "!")):
                chunks.append(cur); cur = []
        if cur: chunks.append(cur)
        evs = []
        for ch in chunks:
            segs = []
            for j, w in enumerate(ch):
                nxt = ch[j + 1]["s"] if j + 1 < len(ch) else min(w["e"], w["s"] + 0.35 + 0.06 * len(w["t"]))
                dur = max(0.08, min(nxt - w["s"], 0.9))
                segs.append(f"{{\\k{int(dur*100)}}}{FIX.get(w['t'], w['t'])} ")
            a = to_out(i, max(ch[0]["s"], c["src0"]))
            b = to_out(i, min(ch[-1]["s"] + 0.35 + 0.06 * len(ch[-1]["t"]), c["src1"]))
            if a is None or b is None: continue
            evs.append([a, b, "".join(segs).strip()])
        for j, ev in enumerate(evs):
            if j + 1 < len(evs): ev[1] = min(ev[1], evs[j + 1][0] - 0.02)
            lines.append(f"Dialogue: 0,{ass_time(ev[0])},{ass_time(ev[1])},Sub,,0,0,0,,{{\\fad(40,40)}}{ev[2]}")

open(f"{HERE}/subs.ass", "w").write(hdr + "\n".join(lines) + "\n")

mk = []
for a, b, lab in MARK:
    sfxs = [k for (k, tt) in sfx_ev if a - 0.2 <= tt < b - 0.01]
    extra = (" · SFX: " + ",".join(sfxs)) if sfxs else ""
    mk.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Mk,,0,0,0,,{lab}{extra}")
open(f"{HERE}/markers.ass", "w").write(hdr + "\n".join(mk) + "\n")

# ------------------------------------------------------------------ render final de la maqueta
vf = f"ass={HERE}/subs.ass" + (f",ass={HERE}/markers.ass" if MAQUETA else "")
if SCALE == 1:
    OUT = f"{HERE}/maqueta_540p.mp4"
    ff("-i", f"{WORK}/video_raw.mp4", "-i", f"{WORK}/mix.wav", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", 26,
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", OUT)
else:
    os.makedirs(f"{os.path.dirname(HERE)}/final", exist_ok=True)
    OUT = f"{os.path.dirname(HERE)}/final/parapente_tiktok_1080x1920.mp4"
    ff("-i", f"{WORK}/video_raw.mp4", "-i", f"{WORK}/mix.wav", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", 19,
       "-maxrate", "18M", "-bufsize", "36M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", OUT)

json.dump(dict(total=TOTAL, scenes=[dict(n=s["n"], t0=s["T0"], dur=s["D"],
                                         cuts=[(c["src0"], c["src1"]) for c in s["cutl"]], vis=s["vis"], sfx=s["sfx"])
                                    for s in SCENES], sfx=sfx_ev), open(f"{HERE}/edl.json", "w"), indent=1, ensure_ascii=False)
print("listo", OUT)
