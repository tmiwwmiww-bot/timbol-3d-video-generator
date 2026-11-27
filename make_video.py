import asyncio
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

def run(cmd):
    print("\n>>>", " ".join(map(str, cmd)), flush=True)
    subprocess.run(list(map(str, cmd)), check=True)

async def make_voice():
    import edge_tts
    text = (ROOT / "scripts" / "narration.txt").read_text(encoding="utf-8")
    communicate = edge_tts.Communicate(text, "id-ID-ArdiNeural", rate="+3%", volume="+0%")
    await communicate.save(str(OUT / "narration.mp3"))

def make_subtitles():
    # Enam subtitle utama mengikuti struktur storyboard 10 detik per scene.
    lines = [
        ("00:00:00,000", "00:00:09,500", "Pernah melihat lampu petromak yang sangat terang tanpa listrik?"),
        ("00:00:10,000", "00:00:19,500", "Pompa tangan memasukkan udara bertekanan ke dalam tangki."),
        ("00:00:20,000", "00:00:29,500", "Tekanan mendorong minyak tanah ke vaporizer hingga menjadi uap."),
        ("00:00:30,000", "00:00:39,500", "Uap bahan bakar bercampur udara lalu menuju pembakar."),
        ("00:00:40,000", "00:00:49,500", "Panas pembakaran membuat gas mantle berpijar sangat terang."),
        ("00:00:50,000", "00:00:59,500", "Inilah perpaduan tekanan, penguapan, dan mantel pijar."),
    ]
    def stamp(t):
        return t.replace(".", ",")
    srt = []
    for i, (a,b,txt) in enumerate(lines, 1):
        srt.extend([str(i), f"{a} --> {b}", txt, ""])
    (OUT / "subtitles.srt").write_text("\n".join(srt), encoding="utf-8")

def main():
    import edge_tts
    asyncio.run(make_voice())
    make_subtitles()

    blender = os.environ.get("BLENDER_BIN", "blender")
    run([blender, "-b", "-t", "2", "--python", ROOT / "scripts" / "create_3d_scene.py"])

    silent = OUT / "petromax_silent.mp4"
    voice = OUT / "narration.mp3"
    subs = OUT / "subtitles.srt"
    final = OUT / "petromax_60s.mp4"

    # Burn subtitles into the video, add narration, and pad/trim to exactly 60 seconds.
    subtitle_filter = "subtitles=" + str(subs).replace("\\", "/").replace(":", r"\:")
    run([
        "ffmpeg", "-y", "-i", silent, "-i", voice,
        "-vf", subtitle_filter,
        "-af", "apad=pad_dur=60,atrim=duration=60",
        "-t", "60", "-r", "12",
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        final
    ])
    print("\nVIDEO SELESAI:", final)

if __name__ == "__main__":
    main()
