#!/usr/bin/env python3
"""Animacion de mapa 2.5D: vuelo con camara inclinada sobre la captura satelital,
Medellin -> San Felix, con ruta luminosa, contador de km, parapente que viaja por la ruta
y baliza en el punto de despegue. Sale 1080x1920 -> reescalado al tamano de la maqueta."""
import math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SAT = os.path.join(HERE, "assets", "mapa_satelital.png")
F_XB = "/root/.fonts/Poppins-ExtraBold.ttf"
F_SB = "/root/.fonts/Poppins-SemiBold.ttf"
F_M = "/root/.fonts/Poppins-Medium.ttf"
W, H = 1080, 1920
MED = (1190.0, 650.0)           # Medellin (centro)
PIN = (1155.0, 511.0)           # San Felix (marcador de tu captura de Google Maps)
KM_TOTAL = 10.2                 # distancia en linea recta (coordenadas del enlace)


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _cr(p0, p1, p2, p3, t):
    return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t
                        + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in (0, 1))


def route_path():
    r = [MED, (1204, 612), (1214, 574), (1224, 542), (1200, 526), (1172, 516), PIN]
    ext = [r[0]] + r + [r[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        for j in range(30):
            out.append(_cr(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], j / 30))
    out.append(PIN)
    return np.array(out, np.float32)


def load_src():
    bgr = cv2.cvtColor(np.array(Image.open(SAT).convert("RGB")), cv2.COLOR_RGB2BGR)
    mask = np.zeros(bgr.shape[:2], np.uint8)
    cv2.circle(mask, (1155, 511), 27, 255, -1)          # quitar el marcador rojo de Google
    return cv2.inpaint(bgr, mask, 7, cv2.INPAINT_TELEA)


# (u, cx, cy, half_width_bottom, yaw_deg)
KEYS = [(0.00, 1196, 696, 222, -5.0), (0.22, 1192, 676, 200, -3.0), (0.55, 1180, 600, 160, 0.5),
        (0.78, 1166, 556, 138, 2.0), (1.00, 1162, 538, 128, 3.0)]


def camera(u):
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= u <= b[0]:
            e = _smooth((u - a[0]) / (b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * e for i in range(1, 5))
    return KEYS[-1][1:]


def homography(cx, cy, hb, yaw):
    ht = hb * 1.32                                        # el fondo se ve mas ancho -> inclinacion
    hh = hb * 2 * 1.78
    ytop, ybot = cy - 0.58 * hh, cy + 0.42 * hh
    pts = np.array([(cx - ht, ytop), (cx + ht, ytop), (cx + hb, ybot), (cx - hb, ybot)], np.float32)
    a = math.radians(yaw)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]], np.float32)
    pts = (pts - (cx, cy)) @ R.T + (cx, cy)
    dst = np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32)
    return cv2.getPerspectiveTransform(pts.astype(np.float32), dst)


def proj(M, pts):
    p = np.asarray(pts, np.float32).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(p, M).reshape(-1, 2)


def pxscale(M, p):
    a, b = proj(M, [p, (p[0] + 1, p[1])])
    return float(np.hypot(*(b - a)))


def make_map_sat(nframes, out, preview=None):
    src = load_src()
    path = route_path()
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
    L = seg[-1]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    va = (np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 170).astype(np.uint8)
    vig = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), va]), "RGBA")
    f_h = ImageFont.truetype(F_M, 34); f_k = ImageFont.truetype(F_XB, 104); f_u = ImageFont.truetype(F_M, 40)
    f_b = ImageFont.truetype(F_XB, 80); f_m = ImageFont.truetype(F_M, 40); f_s = ImageFont.truetype(F_M, 30)
    navy = Image.new("RGB", (W, H), (4, 30, 70))
    proc = None
    if out:
        proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                 "-r", "30", "-i", "-", "-vf", f"scale={int(os.environ.get('SCALE','1'))*540}:{int(os.environ.get('SCALE','1'))*960}:flags=lanczos", "-an", "-c:v", "libx264",
                                 "-preset", "ultrafast", "-crf", "16" if os.environ.get("SCALE","1")=="2" else "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    frames = []
    idxs = range(nframes) if preview is None else [int(p * (nframes - 1)) for p in preview]
    for fi in idxs:
        u = fi / max(nframes - 1, 1)
        cx, cy, hb, yaw = camera(u)
        M = homography(cx, cy, hb, yaw)
        warp = cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        im = Image.fromarray(cv2.cvtColor(warp, cv2.COLOR_BGR2RGB))
        im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=80, threshold=2))
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.9)).enhance(1.16)
        im = Image.blend(im, navy, 0.12).convert("RGBA")
        im = Image.alpha_composite(im, vig)
        d = ImageDraw.Draw(im, "RGBA")

        # --- Medellin: anillo que respira
        mp = proj(M, [MED])[0]
        ma = int(255 * _smooth((u - 0.03) / 0.10))
        rr = (7 + 2.2 * math.sin(fi / 5)) * pxscale(M, MED)
        d.ellipse((mp[0] - rr, mp[1] - rr * .8, mp[0] + rr, mp[1] + rr * .8), outline=(255, 255, 255, int(ma * .7)), width=4)
        d.ellipse((mp[0] - 9, mp[1] - 9, mp[0] + 9, mp[1] + 9), fill=(255, 255, 255, ma))

        # --- ruta luminosa
        p = _smooth((u - 0.16) / 0.56)
        head_s = p * L
        n = int(np.searchsorted(seg, head_s)) + 1
        hp = None
        if n >= 2:
            pts = proj(M, path[:n])
            sc = pxscale(M, path[min(n, len(path)) - 1])
            wcore = float(np.clip(1.5 * sc, 4, 9))
            d.line([tuple(q) for q in pts], fill=(255, 255, 255, 50), width=int(wcore * 3.4), joint="curve")
            d.line([tuple(q) for q in pts], fill=(255, 255, 255, 255), width=int(wcore), joint="curve")
            # destellos que viajan por la ruta
            for k in range(4):
                s_k = (head_s * (((fi * 0.045) + k * 0.25) % 1.0))
                j = int(np.searchsorted(seg, s_k))
                if j < n:
                    q = pts[min(j, len(pts) - 1)]
                    d.ellipse((q[0] - wcore, q[1] - wcore, q[0] + wcore, q[1] + wcore), fill=(255, 255, 255, 120))
            hp = pts[-1]
            d.ellipse((hp[0] - wcore * 1.6, hp[1] - wcore * 1.6, hp[0] + wcore * 1.6, hp[1] + wcore * 1.6), fill=(255, 255, 255, 255))

        # --- parapente que viaja con la ruta
        if hp is not None and u < 0.97:
            bob = 7 * math.sin(fi / 6)
            cxp, cyp = hp[0], hp[1] - 120 + bob
            d.pieslice((cxp - 62, cyp - 26, cxp + 62, cyp + 26), 180, 360, fill=(255, 255, 255, 245), outline=(5, 57, 140, 255), width=3)
            for dx in (-56, -20, 20, 56):
                d.line([(cxp + dx, cyp), (hp[0], hp[1] - 14)], fill=(255, 255, 255, 150), width=2)

        # --- marcador discreto desde el inicio (tambien oculta el borrado del marcador de Google)
        if 0.05 < u <= 0.72:
            pp0 = proj(M, [PIN])[0]
            d.ellipse((pp0[0] - 9, pp0[1] - 9, pp0[0] + 9, pp0[1] + 9), fill=(32, 225, 158, int(255 * _smooth((u - 0.05) / 0.1))), outline=(255, 255, 255, 255), width=3)
        # --- baliza en San Felix
        if u > 0.72:
            pp = proj(M, [PIN])[0]
            k_ = _smooth((u - 0.72) / 0.10)
            bounce = abs(math.sin(k_ * 3.1416 * 1.5)) * (1 - k_) * 130
            for j in range(3):
                ph = ((fi / 40.0) + j / 3.0) % 1.0
                rad = (4 + 20 * ph)
                circ = [(PIN[0] + rad * math.cos(t), PIN[1] + rad * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)]
                d.line([tuple(q) for q in proj(M, circ)] + [tuple(proj(M, circ)[0])], fill=(255, 255, 255, int(210 * (1 - ph))), width=4)
            d.ellipse((pp[0] - 20, pp[1] - 20 - bounce, pp[0] + 20, pp[1] + 20 - bounce), fill=(32, 225, 158, 255), outline=(255, 255, 255, 255), width=6)

        # --- HUD superior (zona segura TikTok)
        ha = int(255 * _smooth((u - 0.04) / 0.12))
        if ha:
            x0 = 72
            d.text((x0, 204), "MEDELLÍN", font=f_h, fill=(255, 255, 255, ha))
            w1 = d.textlength("MEDELLÍN", font=f_h)
            ax = x0 + w1 + 24
            d.line([(ax, 222), (ax + 54, 222)], fill=(255, 255, 255, ha), width=3)
            d.polygon([(ax + 54, 213), (ax + 70, 222), (ax + 54, 231)], fill=(255, 255, 255, ha))
            d.text((ax + 94, 204), "SAN FÉLIX", font=f_h, fill=(255, 255, 255, ha))
            km = KM_TOTAL * p
            d.text((x0, 254), f"{km:4.1f}".strip(), font=f_k, fill=(255, 255, 255, ha))
            kw = d.textlength(f"{km:4.1f}".strip(), font=f_k)
            d.text((x0 + kw + 14, 312), "km", font=f_u, fill=(255, 255, 255, int(ha * .85)))
            d.line([(x0, 386), (x0 + 360 * p, 386)], fill=(255, 255, 255, int(ha * .9)), width=4)
            d.line([(x0, 386), (x0 + 360, 386)], fill=(255, 255, 255, int(ha * .25)), width=2)
            ta = int(255 * _smooth((u - 0.62) / 0.14))
            if ta:
                d.text((x0, 402), "≈ 1 h en carro", font=f_s, fill=(255, 255, 255, int(ta * .85)))
        # --- titulo final
        la = int(255 * _smooth((u - 0.82) / 0.12))
        if la:
            d.text((72, 1010), "SAN FÉLIX", font=f_b, fill=(255, 255, 255, la))
            d.text((76, 1108), "Bello · Antioquia", font=f_m, fill=(255, 255, 255, int(la * .85)))
            d.text((76, 1160), "6.333° N  75.607° O", font=f_s, fill=(255, 255, 255, int(la * .6)))
        rgb = im.convert("RGB")
        if proc: proc.stdin.write(rgb.tobytes())
        frames.append(rgb)
    if proc:
        proc.stdin.close(); proc.wait()
    return frames


if __name__ == "__main__":
    fr = make_map_sat(186, None, preview=[0.02, 0.2, 0.4, 0.6, 0.8, 0.98])
    w, h = 270, 480
    sheet = Image.new("RGB", (w * len(fr), h))
    for i, f in enumerate(fr):
        sheet.paste(f.resize((w, h)), (i * w, 0))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "map_preview.png")
