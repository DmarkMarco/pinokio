import os, subprocess, json, sys
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
DIR = "/home/user/pinokio/video_giragirakids"
CENAS = f"{DIR}/cenas"
AUDIO = f"{DIR}/audio"
TMP = f"{DIR}/tmp"
os.makedirs(TMP, exist_ok=True)

# Duracoes reais das narracoes (em segundos), cena11 sem narracao
duracoes_audio = {
    "01": 17.54, "02": 11.45, "03": 15.46, "04": 13.37,
    "05": 16.46, "06": 13.18, "07": 12.29, "08": 12.82,
    "09": 10.46, "10": 12.10, "11": 11.0,  # narracao CTA (falta) -> 11s silencio + card
}

PAUSA_FIM = 0.6  # pausa apos cada fala
PAD_INI = 0.35   # pausa antes da fala
FPS = 25
W, H = 1280, 720

# Texto do CTA para a cena 11 (sobreposto na imagem)
CTA_LINES = [
    "GOSTOU DA HISTORIA?",
    "DEIXE O LIKE E SE INSCREVA!",
    "TCHAU, TURMINHA! ATE A PROXIMA!",
]

def run(cmd):
    print(">>", " ".join(cmd[:5]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        sys.exit(1)
    return r

segmentos = []
for cena_id, aud_dur in duracoes_audio.items():
    img = f"{CENAS}/cena{cena_id}.jpg"
    aud = f"{AUDIO}/cena{cena_id}.mp3" if cena_id != "11" else None
    total_dur = PAD_INI + aud_dur + PAUSA_FIM
    frames = int(total_dur * FPS)

    # zoompan suave (Ken Burns), alternando zoom-in e zoom-out
    direction = "in" if int(cena_id) % 2 == 1 else "out"
    if direction == "in":
        z = "min(zoom+0.0005,1.10)"
    else:
        z = "if(eq(on,1),1.10,max(zoom-0.0005,1.0))"
    x_expr = "iw/2-(iw/zoom/2)"
    y_expr = "ih/2-(ih/zoom/2)"

    vf = (
        f"scale=1600:900,"
        f"zoompan=z='{z}':x='{x_expr}':y='{y_expr}':d={frames}:s={W}x{H}:fps={FPS}"
    )

    saida_v = f"{TMP}/seg{cena_id}_v.mp4"
    saida_a = f"{TMP}/seg{cena_id}_a.wav"

    # Video: imagem + zoompan
    cmd_v = [
        FFMPEG, "-y", "-loop", "1", "-i", img,
        "-t", f"{total_dur:.3f}",
        "-vf", vf,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-preset", "veryfast", "-crf", "20",
        saida_v
    ]
    run(cmd_v)

    # Audio: narracao com PAD_INI de silencio no inicio
    if aud:
        cmd_a = [
            FFMPEG, "-y",
            "-f", "lavfi", "-t", f"{PAD_INI:.3f}", "-i", "anullsrc=r=44100:cl=stereo",
            "-i", aud,
            "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[out]",
            "-map", "[out]",
            "-t", f"{total_dur:.3f}",
            "-ar", "44100", "-ac", "2",
            saida_a
        ]
    else:
        # silencio para cena 11
        cmd_a = [
            FFMPEG, "-y",
            "-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=r=44100:cl=stereo",
            "-ar", "44100", "-ac", "2",
            saida_a
        ]
    run(cmd_a)
    segmentos.append((saida_v, saida_a))

# Criar arquivo de concat para ffmpeg
concat_path = f"{TMP}/concat.txt"
with open(concat_path, "w") as f:
    for (v, a) in segmentos:
        f.write(f"file '{v}'\n")
        f.write(f"file '{a}'\n")

# Concatenar tudo (formato "concat" demuxer precisa de pares de mesmo codec)
# Usar filtro concat para garantir sincronia
n = len(segmentos)
inputs = []
for (v, a) in segmentos:
    inputs.extend(["-i", v])
    inputs.extend(["-i", a])

filtro_parts = []
for i in range(n):
    vi = i*2
    ai = i*2+1
    filtro_parts.append(f"[{vi}:v][{ai}:a]")
filtro = "".join(filtro_parts) + f"concat=n={n}:v=1:a=1[v][a]"

out_final = f"{DIR}/Brincar_e_Estudar_com_os_Amigos_GiraGiraKids.mp4"
cmd_final = [
    FFMPEG, "-y", *inputs,
    "-filter_complex", filtro,
    "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-preset", "medium", "-crf", "20",
    "-c:a", "aac", "-b:a", "192k",
    "-movflags", "+faststart",
    "-shortest",
    out_final
]
run(cmd_final)

print("\n=== VIDEO FINAL ===")
print(out_final)
subprocess.run([FFMPEG, "-i", out_final, "-hide_banner"], capture_output=True, text=True)
