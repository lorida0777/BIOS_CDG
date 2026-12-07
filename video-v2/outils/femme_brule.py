"""Transition scène 1 -> 2 (version validée sur la vidéo Comptabilité) : la boule de feu embrase le clip, en transparence.

Calcule une vidéo opaque de 11,8 à 13,9 s (temps de la scène 1) :
  image de la femme (même zoom et même voile bleu nuit que dans la scène)
  -> brûlure qui part de ses mains : bord carbonisé, braises, trou sur la page orange
  -> boule de feu (assets/footage/boule-de-feu.mp4) ajoutée en mode écran sur le front de flamme.
Usage : python femme_brule.py <clip-1080.mp4> <boule-de-feu.mp4> <sortie.mp4> [T0] [ZOOM]
  T0   = début du feu dans la scène 1 (s) ; ZOOM = zoom de #s1-vid à cet instant
Déterministe : même résultat à chaque exécution.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boule_de_feu import fbm, radius  # noqa: E402

W, H, FPS = 1920, 1080, 30
T0, DUR = (float(sys.argv[4]) if len(sys.argv) > 4 else 11.8), 2.1
N = int(round(DUR * FPS))
CX, CY = 1100.0, 600.0          # même centre que la boule de feu validée
ZOOM = float(sys.argv[5]) if len(sys.argv) > 5 else 1.077   # zoom de #s1-vid à ce moment

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dx, dy = xx - CX, yy - CY
dist = np.sqrt(dx * dx + dy * dy)

# --- voile #s1-bg (dégradé horizontal) et #s1-vign, identiques au CSS ---------
fx = xx / W
bg_a = np.interp(fx, [0, .35, .58, 1], [.9, .78, .3, .12]).astype(np.float32)[..., None]
bg_c = np.stack([np.interp(fx, [0, .35, .58, 1], c) for c in ([11, 11, 15, 15], [24, 24, 33, 33], [48, 48, 64, 64])], -1).astype(np.float32)
vx, vy = .65 * W, .45 * H
rx, ry = max(vx, W - vx) * 2 ** .5, max(vy, H - vy) * 2 ** .5
vr = np.sqrt(((xx - vx) / rx) ** 2 + ((yy - vy) / ry) ** 2)
vg_a = (.45 * np.clip((vr - .5) / .5, 0, 1)).astype(np.float32)[..., None]
vg_c = np.array([5, 12, 28], np.float32)

# --- page orange révélée (même dégradé que #s1-sheet) -------------------------
pr = np.sqrt(((xx - .5 * W) / (.5 * W * 2 ** .5)) ** 2 + ((yy - .45 * H) / (.55 * H * 2 ** .5)) ** 2)
pt = np.clip(pr / .55, 0, 1)[..., None]
page = np.array([0xf3, 0x9a, 0x4e], np.float32) * (1 - pt) + np.array([0xe8, 0x7a, 0x28], np.float32) * pt

NAVY = np.array([0x19, 0x33, 0x57], np.float32)
CHAR = np.array([28, 12, 6], np.float32)
ASH = np.array([34, 10, 4], np.float32)
EMBER = np.array([255, 150, 40], np.float32)
EMBER_HOT = np.array([255, 225, 150], np.float32)


def reader(path, vf, ss):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss}", "-i", path, "-vf", vf, "-frames:v", str(N),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)


def read(p):
    b = p.stdout.read(W * H * 3)
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)


def fire_scale(t):
    u = t / DUR
    return 1 + 0.15 * u * u      # power2.in, comme l'animation validée


def main(woman, fire, out):
    cw, ch = W / ZOOM, H / ZOOM
    pw = reader(woman, f"fps={FPS},crop={cw:.1f}:{ch:.1f}:(iw-{cw:.1f})/2:(ih-{ch:.1f})/2,scale={W}:{H}:flags=lanczos", T0)
    pf = reader(fire, f"fps={FPS},scale={W}:{H}", 0)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "16",
                            "-g", "10", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    hy, hx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    for i in range(N):
        t = i / FPS
        img = read(pw)
        # version validée : la femme s'assombrit (opacité 1 -> 0,5 sur le fond bleu nuit, de 12,2 à 13,6 s)
        u = min(max((t - 0.4) / 1.4, 0), 1)   # de T0 + 0,4 à T0 + 1,8 s
        op = 1 - 0.5 * u * u
        img = img * op + NAVY * (1 - op)
        img = img * (1 - bg_a) + bg_c * bg_a
        img = img * (1 - vg_a) + vg_c * vg_a
        s = fire_scale(t)

        # boule de feu validée : même centre (1100, 600) et même agrandissement 1 -> 1,15, posée en mode écran
        f = read(pf)
        sx = (1100 + (xx[0] - CX) / s).astype(np.int32).clip(0, W - 1)
        sy = (600 + (yy[:, 0] - CY) / s).astype(np.int32).clip(0, H - 1)
        f = f[sy][:, sx]
        img = 255 - (255 - np.clip(img, 0, 255)) * (255 - f) / 255
        enc.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    sys.exit(enc.wait())


if __name__ == "__main__":
    main(*sys.argv[1:4])
