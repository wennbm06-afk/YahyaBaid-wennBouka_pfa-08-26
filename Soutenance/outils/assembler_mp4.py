# Assemble les images horodatées (liste.txt) en vidéo WebM ou MP4 à 25 i/s via le flux image2pipe de ffmpeg.
import subprocess, sys, pathlib
liste, ffmpeg, sortie = sys.argv[1:4]
PLAFOND = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9  # durée maximale d'une image (attentes du serveur)
fichiers, durees = [], []
for l in pathlib.Path(liste).read_text().splitlines():
    if l.startswith("file "): fichiers.append(l[6:-1])
    elif l.startswith("duration "): durees.append(min(float(l[9:]), PLAFOND))
fichiers = fichiers[:len(durees)]
flux = pathlib.Path(sortie).with_suffix(".mjpeg"); fo = open(flux, "wb")
cmd = ([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "25", "-i", str(flux),
    "-vf", "scale=1280:800:out_range=tv,format=yuv420p", "-color_range", "tv", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "stillimage", "-movflags", "+faststart", "-an", sortie])
t = 0.0; n = 0
for f, d in zip(fichiers, durees):
    data = pathlib.Path(f).read_bytes(); t += d
    while n < round(t * 25): fo.write(data); n += 1
fo.close(); r = subprocess.run(cmd); flux.unlink(); print("images vidéo :", n, "durée :", n / 25, "s ; code", r.returncode)
