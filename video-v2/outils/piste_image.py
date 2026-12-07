"""Piste image de la version 2 « Nuit de clôture » (plans Pexels étalonnés bleu nuit / orange).

Produit deux vidéos 1920x1080, 30 i/s, sans son :
  assets/footage/piste-a.mp4 : 0 -> 38,4 s (scènes 1 à 4, avec leurs transitions)
  assets/footage/piste-b.mp4 : l'aube de la scène 5 (10,45 s), posée à 37,4 s
Le recul 4 -> 5 (le plan de l'analyste rétrécit au-dessus de l'aube) est animé dans index.html.

Usage (depuis video-v2) : python outils/piste_image.py
Les clips bruts sont dans ../video/assets/footage/pexels (non versionnés, voir STORYBOARD-v2.md).
"""
import subprocess

PX = "../video/assets/footage/pexels/"
EXCEL = "../video/assets/footage/excel-1080.mp4"   # déjà étalonné pour la version 1
FPS = 30

# Étalonnage cinéma : ombres bleu nuit, lumières orange, léger contraste, vignetage
COOL = "eq=contrast=1.08:saturation=0.85,colorbalance=rs=-0.08:gs=-0.02:bs=0.10:rh=0.08:gh=0.02:bh=-0.08,vignette=PI/5"
WARM = "eq=contrast=1.06:saturation=1.0:brightness=0.03,colorbalance=rs=0.02:gs=-0.01:bs=0.02:rm=0.16:gm=0.04:bm=-0.12:rh=0.20:gh=0.06:bh=-0.18,vignette=PI/5"
LITE = "eq=contrast=1.04,colorbalance=rh=0.05:bh=-0.05"
FIT = "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080"

# (source, entrée dans la source, début global, filtre en plus, transition vers le suivant, durée transition)
# Le plan suivant commence (globalement) au début de la transition.
A = [
    (PX + "p8479056.mp4", 0.5, 0.0, COOL, "fade", 0.034),                       # 1a très gros plan colonne
    (EXCEL, 1.0, 3.0, LITE, "fade", 0.034),                                       # 1b homme au clavier
    (EXCEL, 6.0, 6.4, LITE + ",crop=1100:619:300:40,scale=1920:1080,gblur=sigma=9", "zoomin", 0.8),  # 1c écran flou
    (PX + "p33637800.mp4", 1.0, 9.4, COOL, "fade", 0.034),                      # 2a ville de nuit (noms)
    (PX + "p15510227.mp4", 6.0, 12.7, COOL, "fade", 0.7),                        # 2b autoroute (étiquettes)
    (PX + "p33637800.mp4", 8.0, 17.2, COOL, "fade", 1.5),                        # 3 ville, froide
    (PX + "p33637800.mp4", 8.0 + 2.4, 19.6, WARM, "hblur", 0.8),                 # 3 ville, chaude (même source, raccord)
    (PX + "p7687972.mp4", 2.0, 23.2, COOL, "fade", 0.034),                       # 4a Collecter
    (PX + "p7055346.mp4", 1.5, 26.05, COOL + ",gblur=sigma=1.2", "fade", 0.034), # 4b Rapprocher ($ adoucis)
    (PX + "p8479056.mp4", 3.0, 28.35, COOL, "fade", 0.034),                      # 4c Expliquer
    (PX + "p8293495.mp4", 3.0, 30.8, COOL, "fade", 0.034),                       # 4d Calculer
    (PX + "p36418660.mp4", 3.0, 33.2, COOL, None, 0),                            # 4e Piloter
]
END_A = 38.4
TRAIL = (PX + "p9299639.mp4", 8.0, 16.85, 1.2)   # traînée de phares en mode écran sur le raccord 2 -> 3


def run(cmd):
    print(" ".join(cmd)[:200], "...")
    subprocess.run(cmd, check=True)


def piste_a(out):
    ins, chains = [], []
    for i, (src, ss, start, extra, tr, d) in enumerate(A):
        end = A[i + 1][2] + d if i + 1 < len(A) else END_A
        dur = end - start
        ins += ["-ss", f"{ss}", "-t", f"{dur + 0.2:.3f}", "-i", src]
        chains.append(f"[{i}:v]{FIT},fps={FPS},{extra},trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=1/{FPS}[s{i}]")
    cur = "s0"
    for i in range(1, len(A)):
        tr, d = A[i - 1][4], A[i - 1][5]
        off = A[i][2]
        chains.append(f"[{cur}][s{i}]xfade=transition={tr}:duration={d:.3f}:offset={off:.3f}[x{i}]")
        cur = f"x{i}"
    # traînée de phares : plan en pose longue ajouté en mode écran pendant le raccord
    k = len(A)
    src, ss, at, dur = TRAIL
    ins += ["-ss", f"{ss}", "-t", f"{dur}", "-i", src]
    chains.append(f"[{k}:v]{FIT},fps={FPS},eq=brightness=0.05:contrast=1.3,colorbalance=rh=0.15:bh=-0.1,"
                  f"fade=t=in:st=0:d=0.35,fade=t=out:st={dur - 0.45}:d=0.45,trim=duration={dur},setpts=PTS-STARTPTS,"
                  f"tpad=start_duration={at}:stop_duration={END_A}:color=black,trim=duration={END_A},format=gbrp[tr]")
    chains.append(f"[{cur}]trim=duration={END_A},format=yuv420p[base];[base]format=gbrp[bg];[bg][tr]blend=all_mode=screen,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(chains), "-map", "[v]", "-an",
         "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-g", "15", "-movflags", "+faststart", out])


def piste_b(out):
    run(["ffmpeg", "-v", "error", "-y", "-ss", "0", "-t", "10.6", "-i", PX + "p6182810.mp4",
         "-vf", f"{FIT},fps={FPS},{COOL},trim=duration=10.45,format=yuv420p", "-an",
         "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-g", "15", "-movflags", "+faststart", out])


if __name__ == "__main__":
    piste_a("assets/footage/piste-a.mp4")
    piste_b("assets/footage/piste-b.mp4")
