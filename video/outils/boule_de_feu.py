"""Boule de feu procédurale (aucun clip externe) pour la transition scène 1 -> 2.

Sortie : vidéo 1920x1080, 30 i/s, fond noir pur, à poser en mix-blend-mode: screen.
Usage : python boule_de_feu.py sortie.mp4
Tout est déterministe (graine fixe) : même fichier à chaque exécution.
"""
import subprocess
import sys

import numpy as np

W, H = 960, 540          # calcul en demi-résolution, agrandi ensuite (le feu est doux)
FPS, DUR = 30, 2.15
N = int(round(FPS * DUR))
CX, CY = 1100 / 1920 * W, 600 / 1080 * H   # au niveau de ses mains
rng = np.random.default_rng(20261204)

# --- bruit de valeur 3D périodique -------------------------------------------
L = 64
LAT = rng.random((L, L, L), dtype=np.float32)


def vnoise(x, y, z):
    xi, yi, zi = np.floor(x), np.floor(y), np.floor(z)
    xf, yf, zf = x - xi, y - yi, z - zi
    u, v, w = (t * t * (3 - 2 * t) for t in (xf, yf, zf))
    xi, yi, zi = (a.astype(np.int64) % L for a in (xi, yi, zi))
    x1, y1, z1 = (xi + 1) % L, (yi + 1) % L, (zi + 1) % L
    c = lambda a, b, d: LAT[a, b, d]
    l0 = c(xi, yi, zi) * (1 - u) + c(x1, yi, zi) * u
    l1 = c(xi, y1, zi) * (1 - u) + c(x1, y1, zi) * u
    l2 = c(xi, yi, z1) * (1 - u) + c(x1, yi, z1) * u
    l3 = c(xi, y1, z1) * (1 - u) + c(x1, y1, z1) * u
    return (l0 * (1 - v) + l1 * v) * (1 - w) + (l2 * (1 - v) + l3 * v) * w


def fbm(x, y, z, oct=5):
    s, a, f, n = 0.0, 0.5, 1.0, 0.0
    for _ in range(oct):
        s = s + a * vnoise(x * f, y * f, z * f + 17.0 * f)
        n += a
        a *= 0.5
        f *= 2.03
        x, y = 0.8 * x - 0.6 * y + 5.2, 0.6 * x + 0.8 * y + 1.3   # rotation : pas de motif en losange
    return s / n


# --- palette température -> couleur ------------------------------------------
STOPS = np.array([0.0, 0.18, 0.38, 0.58, 0.78, 0.92, 1.0], dtype=np.float32)
COLS = np.array([[0, 0, 0], [70, 8, 0], [175, 38, 4], [240, 105, 18],
                 [255, 170, 55], [255, 225, 140], [255, 250, 225]], dtype=np.float32)


def palette(t):
    t = np.clip(t, 0, 1)
    out = np.empty(t.shape + (3,), np.float32)
    for k in range(3):
        out[..., k] = np.interp(t, STOPS, COLS[:, k])
    return out


# --- étincelles ---------------------------------------------------------------
NS = 220
sp_t0 = rng.uniform(0.05, 0.9, NS)
sp_ang = rng.uniform(0, 2 * np.pi, NS)
sp_v = rng.uniform(140, 420, NS)          # px/s en demi-résolution
sp_life = rng.uniform(0.5, 1.1, NS)
sp_size = rng.uniform(0.8, 1.8, NS)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dx, dy = xx - CX, yy - CY
dist = np.sqrt(dx * dx + dy * dy)


def radius(t):
    """Rayon en px (demi-résolution) : petit éclat, puis embrasement qui couvre l'écran."""
    p = t / DUR
    return 10 + 70 * (1 - np.exp(-t * 6)) + 640 * p ** 2.4


def frame(i):
    t = i / FPS
    R = radius(t)
    k = 1.0 / (26 + 0.38 * R)                 # les volutes grandissent avec la boule
    px, py = dx * k, dy * k - t * 1.6         # montée des flammes
    z = t * 1.3
    q = fbm(px + 3.1, py, z, 4)
    n = fbm(px + 1.8 * q, py + 1.8 * q, z * 1.4, 5)       # domaine déformé : volutes
    r = 1 - np.abs(2 * fbm(px * 1.7 + 9.0, py * 1.7 - t * 1.2, z * 2.0, 4) - 1)   # langues de flamme
    smoke = np.clip((fbm(px * 0.9 + 30, py * 0.9, z, 3) - 0.38) / 0.25, 0, 1)    # poches sombres
    dn = dist / R - 1.1 * (n - 0.5) * 2 * 0.55
    dens = np.clip((1.0 - dn) / 0.45, 0, 1)
    dens = dens * dens * (3 - 2 * dens)
    temp = dens * (0.18 + 0.5 * n + 0.42 * r ** 2.5) * (0.55 + 0.45 * smoke)
    core = np.clip(1 - dist / (0.45 * R + 1), 0, 1) ** 2
    temp = temp + 0.22 * core * dens * (1 - t / DUR * 0.6)
    img = palette(temp ** 1.15 * 1.1)
    # étincelles additives
    for s in range(NS):
        a = t - sp_t0[s]
        if a < 0 or a > sp_life[s]:
            continue
        fade = (1 - a / sp_life[s]) ** 1.5
        for tr in range(4):
            aa = max(a - tr * 0.012, 0)
            d = sp_v[s] * (1 - np.exp(-aa * 2.2)) / 2.2 + R * 0.35
            sx = CX + np.cos(sp_ang[s]) * d
            sy = CY + np.sin(sp_ang[s]) * d - 40 * aa * aa
            x0, y0 = int(sx), int(sy)
            if 1 <= x0 < W - 2 and 1 <= y0 < H - 2:
                g = fade * (1 - tr * 0.22) * sp_size[s]
                img[y0 - 1:y0 + 2, x0 - 1:x0 + 2] += np.array([255, 190, 90], np.float32) * g * 0.35
                img[y0, x0] += np.array([255, 230, 160], np.float32) * g * 0.8
    return np.clip(img, 0, 255).astype(np.uint8)


def main(out):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
           "-c:v", "libx264", "-crf", "16", "-g", "10", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == "__main__":
    main(sys.argv[1])
