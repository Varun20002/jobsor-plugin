#!/usr/bin/env python3
"""Makes the README pictures in docs/images from page.html and example.py. Everything in them is made up.

Usage: python3 -B make.py <path of Chrome or chrome-headless-shell>     (needs Pillow, and macOS for the picture of the resume PDF)
The mail must pass JOBSOR's own message check and the resume is made by JOBSOR's own script, so both look as they do in real use.
"""
import base64, json, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import example

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILLS, OUT = ROOT / "plugins/jobsor/skills", ROOT / "docs/images"
# scene: (steps shown one by one, milliseconds per step, milliseconds on the full picture)
SCENES = {"round": (7, 420, 1900), "jobs": (4, 380, 2900), "people": (4, 380, 3000), "mail": (8, 450, 4800),
          "report": (3, 600, 3000), "reply": (4, 700, 4000)}
STILLS = {"jobs": "jobs", "people": "people", "mail": "mail-and-resume", "report": "report"}


def main(chrome):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "mail.json").write_text(json.dumps(example.MAIL))
        (t / "resume.json").write_text(json.dumps(example.RESUME))
        subprocess.run([sys.executable, "-I", SKILLS / "send/scripts/check_message.py", t / "mail.json"], check=True)
        subprocess.run([sys.executable, "-I", SKILLS / "resume/scripts/resume_pdf.py", t / "resume.json", t / "resume.pdf"], check=True)
        subprocess.run(["qlmanage", "-t", "-s", "2000", "-o", t, t / "resume.pdf"], check=True, capture_output=True)
        png = base64.b64encode((t / "resume.pdf.png").read_bytes()).decode()
        page = (HERE / "page.html").read_text()
        data = f"<script>MAIL={json.dumps(example.MAIL)};RESUME='data:image/png;base64,{png}'</script>"
        (t / "p.html").write_text(page.replace("<body>", "<body>" + data, 1))

        def shot(name, query, scale):
            subprocess.run([chrome, "--headless", "--hide-scrollbars", f"--user-data-dir={t}/u{name}", f"--force-device-scale-factor={scale}",
                            "--window-size=1280,686", f"--screenshot={t}/{name}.png", f"file://{t}/p.html?{query}"],
                           check=True, capture_output=True, timeout=60)
            return Image.open(t / f"{name}.png").convert("RGB")

        frames = [(s, i, ms if i < n else hold) for s, (n, ms, hold) in SCENES.items() for i in range(1, n + 1)]
        with ThreadPoolExecutor(5) as pool:
            shots = list(pool.map(lambda f: shot(f"{f[0]}{f[1]}", f"s={f[0]}&n={f[1]}", 1), frames))
            stills = list(pool.map(lambda s: shot("still" + s, f"s={s}&still=1", 2), STILLS))
        OUT.mkdir(parents=True, exist_ok=True)
        sheet_of_paper = Image.open(t / "resume.pdf.png").convert("RGB")
        framed = Image.new("RGB", (sheet_of_paper.width + 120, sheet_of_paper.height + 120), "#e3ebe6")
        framed.paste(sheet_of_paper, (60, 60))
        framed.quantize(64, dither=Image.Dither.NONE).save(OUT / "resume.png", optimize=True)
        for s, im in zip(STILLS, stills):
            im.quantize(128, dither=Image.Dither.NONE).save(OUT / f"{STILLS[s]}.png", optimize=True)
        sheet = Image.new("RGB", (1280, 686 * len(SCENES)))
        ends = [im for (s, i, _), im in zip(frames, shots) if i == SCENES[s][0]]
        for k, im in enumerate(ends):
            sheet.paste(im, (0, 686 * k))
        palette = sheet.quantize(96)
        gif = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in shots]
        gif[0].save(OUT / "demo.gif", save_all=True, append_images=gif[1:], duration=[f[2] for f in frames], loop=0, optimize=False)
    for f in sorted(OUT.iterdir()):
        print(f.name, Image.open(f).size, f"{f.stat().st_size // 1024} KB")
    print("seconds:", sum(f[2] for f in frames) / 1000)


if __name__ == "__main__":
    main(sys.argv[1])
