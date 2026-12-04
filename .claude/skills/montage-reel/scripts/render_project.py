#!/usr/bin/env python3
"""Rendu MP4 H.264 d'un projet du « Studio de montage ».

Prend le fichier projet (.json exporté par le studio, ou écrit à la main
selon references/format-projet.md) + le dossier des rushes, et produit une
vidéo prête pour Instagram / TikTok / YouTube / Facebook :
H.264 + AAC, 30 i/s, yuv420p, faststart.

Usage :
  python3 render_project.py projet.json --media ./rushes --out reel.mp4
  python3 render_project.py projet.json --media ./rushes --out apercu.mp4 --draft

Options :
  --draft         720p, encodage rapide (pour valider le rythme)
  --music FICHIER remplace la musique du projet
  --no-slots      les plans « à filmer » sans média sont supprimés au lieu
                  d'être rendus en aplat de couleur
Dépendances : ffmpeg (avec libx264), python3, Pillow.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")
FPS = 30
TD = 0.35

BRANDS = {
    "fighter": dict(acc="#d0121f", acc2="#e0b45c", dark="#0c0c0d", dark2="#2a0508",
                    disp="Anton-Regular.ttf", mark="FIGHTER ACADEMY · LE TAMPON"),
    "immo": dict(acc="#0b8f8c", acc2="#f4c04e", dark="#0e2a31", dark2="#06434a",
                 disp="PlayfairDisplay-Black.ttf", mark="IMMO RÉSEAU · LA RÉUNION"),
}
FMTS = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}
FX = {
    "none": "",
    "punch": "eq=contrast=1.15:saturation=1.25",
    "dojo": "hue=s=0,eq=contrast=1.3:brightness=-0.03",
    "tropical": "eq=saturation=1.35:contrast=1.05:brightness=0.03",
    "cine": "eq=contrast=1.12:saturation=0.85:brightness=-0.03,vignette=PI/4.5",
    "luxe": "eq=contrast=1.06:saturation=1.1:brightness=0.04",
}
XFADE = {"fade": "fade", "whip": "slideleft", "zoom": "zoomin", "flash": "fadewhite", "glitch": "pixelize"}
ANIM_IN = 0.25


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.stderr.write(" ".join(cmd)[:2000] + "\n" + r.stderr[-3000:] + "\n")
        raise SystemExit("ffmpeg a échoué (voir ci-dessus)")
    return r.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
               "-of", "json", path])
    j = json.loads(out)
    kinds = {s["codec_type"] for s in j.get("streams", [])}
    return float(j.get("format", {}).get("duration") or 0), "audio" in kinds


def hex2rgb(h, a=255):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), max(8, int(size)))


def wrap(draw, text, fnt, maxw):
    lines, line = [], ""
    for w in str(text).split():
        t = (line + " " + w).strip()
        if draw.textlength(t, font=fnt) > maxw and line:
            lines.append(line)
            line = w
        else:
            line = t
    if line:
        lines.append(line)
    return lines


def find_media(name, media_dir):
    if not name:
        return None
    p = os.path.join(media_dir, name)
    if os.path.exists(p):
        return p
    low = name.lower()
    for root, _, files in os.walk(media_dir):
        for f in files:
            if f.lower() == low:
                return os.path.join(root, f)
    return None


# ------------------------------------------------------------ images fixes
def gradient(W, H, c0, c1):
    import numpy as np
    a, b = np.array(hex2rgb(c0)[:3], float), np.array(hex2rgb(c1)[:3], float)
    yy, xx = np.mgrid[0:H, 0:W]
    k = np.clip((xx / W * 0.4 + yy / H) / 1.4, 0, 1)[..., None]
    return Image.fromarray((a + (b - a) * k).astype("uint8"), "RGB")


def card_png(c, br, W, H, u, path):
    img = gradient(W, H, c.get("bg") or (br["acc"] if c["kind"] == "card" else br["dark"]), br["dark2"])
    if c["kind"] == "card" and c.get("title"):
        d = ImageDraw.Draw(img)
        f = font(br["disp"], 110 * u)
        lines = wrap(d, c["title"].upper(), f, W * 0.8)
        lh = 118 * u
        y0 = H / 2 - (len(lines) - 1) / 2 * lh
        for i, l in enumerate(lines):
            d.text((W / 2, y0 + i * lh), l, font=f, fill="white", anchor="mm")
        yb = H / 2 + len(lines) / 2 * lh + 10 * u
        d.rectangle([W / 2 - 60 * u, yb, W / 2 + 60 * u, yb + 8 * u], fill=br["acc2"])
    img.save(path)


def text_png(x, br, W, H, path, cur_word=None):
    """Dessine un texte du projet sur un calque transparent plein cadre."""
    u = min(W, H) / 1080 * float(x.get("size") or 1)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = H * float(x.get("y", 0.5))
    col = x.get("color") or "#ffffff"
    txt = str(x.get("text", ""))
    st = x.get("style", "hook")
    if st == "hook":
        f = font(br["disp"], 92 * u)
        L = wrap(d, txt.upper(), f, W * 0.84)
        lh = 106 * u
        for i, l in enumerate(L):
            y = cy + (i - (len(L) - 1) / 2) * lh
            w = d.textlength(l, font=f)
            d.rectangle([W / 2 - w / 2 - 22 * u, y - lh / 2 + 4 * u, W / 2 + w / 2 + 22 * u, y + lh / 2 - 4 * u],
                        fill=br["acc2"] if i % 2 else br["acc"])
            d.text((W / 2, y + 4 * u), l, font=f, fill="#111111" if i % 2 else col, anchor="mm")
    elif st == "big":
        f = font(br["disp"], 190 * u)
        L = wrap(d, txt if any(ch.isdigit() for ch in txt) else txt.upper(), f, W * 0.9)
        lh = 196 * u
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        for i, l in enumerate(L):
            sd.text((W / 2, cy + (i - (len(L) - 1) / 2) * lh + 10 * u), l, font=f, fill=(0, 0, 0, 150), anchor="mm")
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18 * u)))
        d = ImageDraw.Draw(img)
        for i, l in enumerate(L):
            d.text((W / 2, cy + (i - (len(L) - 1) / 2) * lh + 10 * u), l, font=f,
                   fill=x.get("color") or br["acc2"], anchor="mm")
    elif st == "sub":
        f = font("ArchivoBlack-Regular.ttf", 64 * u)
        words = txt.split()
        sp = d.textlength(" ", font=f)
        lines, line, lw = [], [], 0
        for i, w in enumerate(words):
            ww = d.textlength(w.upper(), font=f)
            if lw + ww > W * 0.82 and line:
                lines.append((line, lw))
                line, lw = [], 0
            line.append((w, i, ww))
            lw += ww + sp
        if line:
            lines.append((line, lw))
        lh = 80 * u
        for li, (ln, lw) in enumerate(lines):
            xx = W / 2 - (lw - sp) / 2
            y = cy + (li - (len(lines) - 1) / 2) * lh
            for w, i, ww in ln:
                hi = i == cur_word
                d.text((xx, y), w.upper(), font=f, fill=br["acc2"] if hi else col, anchor="lm",
                       stroke_width=int(6 * u), stroke_fill="black")
                xx += ww + sp
    elif st in ("lower", "cta"):
        f = font("Archivo-ExtraBold.ttf", (52 if st == "lower" else 50) * u)
        L = wrap(d, txt, f, W * (0.76 if st == "lower" else 0.74))
        lh = (64 if st == "lower" else 62) * u
        w = max(d.textlength(l, font=f) for l in L) + (56 if st == "lower" else 90) * u
        h = len(L) * lh + (28 if st == "lower" else 40) * u
        if st == "lower":
            x0 = W * 0.07
            d.rectangle([x0, cy - h / 2, x0 + w, cy + h / 2], fill=(10, 10, 12, 200))
            d.rectangle([x0, cy - h / 2, x0 + 12 * u, cy + h / 2], fill=br["acc"])
            for i, l in enumerate(L):
                d.text((x0 + 34 * u, cy - h / 2 + 14 * u + lh / 2 + i * lh), l, font=f, fill=col, anchor="lm")
        else:
            r = min(h / 2, 36 * u)
            d.rounded_rectangle([W / 2 - w / 2 - 8 * u, cy - h / 2 - 8 * u, W / 2 + w / 2 + 8 * u, cy + h / 2 + 8 * u],
                                radius=r + 8 * u, outline=br["acc2"], width=int(5 * u))
            d.rounded_rectangle([W / 2 - w / 2, cy - h / 2, W / 2 + w / 2, cy + h / 2], radius=r, fill=br["acc"])
            for i, l in enumerate(L):
                d.text((W / 2, cy - h / 2 + 20 * u + lh / 2 + i * lh), l, font=f, fill=col, anchor="mm")
    img.save(path)


def mark_png(text, W, H, path):
    u = min(W, H) / 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("Archivo-ExtraBold.ttf", 26 * u)
    d.rectangle([46 * u, 56 * u, 54 * u, 86 * u], fill=(255, 255, 255, 220))
    d.text((64 * u, 58 * u), text, font=f, fill=(255, 255, 255, 220), stroke_width=1, stroke_fill=(0, 0, 0, 90))
    img.save(path)


# ------------------------------------------------------------ segments
def atempo_chain(s):
    parts = []
    while s < 0.5:
        parts.append("atempo=0.5")
        s /= 0.5
    while s > 2:
        parts.append("atempo=2")
        s /= 2
    parts.append(f"atempo={s:.4f}")
    return ",".join(parts)


def render_segment(i, c, nxt_trans, ctx):
    W, H, tmp, br, enc = ctx["W"], ctx["H"], ctx["tmp"], ctx["br"], ctx["enc"]
    dur = float(c["dur"])
    pad = TD if nxt_trans and nxt_trans != "cut" else 0
    speed = float(c.get("speed") or 1)
    vout, aout = os.path.join(tmp, f"seg{i:03d}.mp4"), os.path.join(tmp, f"seg{i:03d}.wav")
    src = c.get("_path")
    nfr = max(1, int(dur * FPS))
    zoom = (f"zoompan=z='1+0.12*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
            if c.get("kb") else "")
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
    fx = FX.get(c.get("fx") or "none", "")
    vf = []
    if c["kind"] == "video" and src:
        inp = ["-ss", f"{float(c.get('in') or 0):.3f}", "-t", f"{dur * speed + 0.1:.3f}", "-i", src]
        vf.append(f"setpts=PTS/{speed}")
    elif c["kind"] == "image" and src:
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", src]
    else:
        png = os.path.join(tmp, f"card{i:03d}.png")
        card_png(c, br, W, H, min(W, H) / 1080, png)
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", png]
        fx = ""
    vf += [f"fps={FPS}", cover.rstrip(",")]
    if zoom:
        vf.append(zoom)
    if fx:
        vf.append(fx)
    vf.append(f"trim=duration={dur:.3f}")
    if pad:
        vf.append(f"tpad=stop_mode=clone:stop_duration={pad}")
    vf += ["format=yuv420p", "settb=AVTB"]
    run(["ffmpeg", "-y", "-v", "error", *inp, "-vf", ",".join(vf), "-an", "-r", str(FPS),
         "-c:v", "libx264", "-preset", enc["seg_preset"], "-crf", "12", vout])
    # son du plan
    if c["kind"] == "video" and src and c.get("_has_audio") and not c.get("mute"):
        af = f"{atempo_chain(speed)},volume={ctx['clipVol']},apad,atrim=duration={dur:.3f},aresample=48000"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{float(c.get('in') or 0):.3f}", "-i", src, "-vn",
             "-af", af, "-ac", "2", aout])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", f"{dur:.3f}", aout])
    return vout, aout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--media", default=".")
    ap.add_argument("--out", default="reel.mp4")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--music")
    ap.add_argument("--no-slots", action="store_true")
    a = ap.parse_args()

    P = json.load(open(a.project, encoding="utf-8"))
    br = BRANDS.get(P.get("brand"), BRANDS["fighter"])
    W, H = FMTS.get(P.get("fmt", "9:16"), (1080, 1920))
    if a.draft:
        W, H = int(W * 2 / 3) // 2 * 2, int(H * 2 / 3) // 2 * 2
    enc = dict(seg_preset="ultrafast" if a.draft else "veryfast", preset="veryfast" if a.draft else "medium",
               crf="23" if a.draft else "18")
    clips = []
    missing = []
    for c in P.get("clips", []):
        c = dict(c)
        if c.get("kind") in ("video", "image"):
            p = find_media(c.get("mname"), a.media)
            if not p:
                missing.append(c.get("mname"))
                c["kind"] = "slot"
            else:
                c["_path"] = p
                if c["kind"] == "video":
                    d, has_a = probe(p)
                    c["_has_audio"] = has_a
                    c["in"] = min(float(c.get("in") or 0), max(0, d - float(c["dur"]) * float(c.get("speed") or 1)))
        if c["kind"] == "slot" and a.no_slots:
            continue
        clips.append(c)
    if not clips:
        raise SystemExit("Aucun plan à rendre.")
    if missing:
        print("Médias introuvables (rendus en aplat) :", ", ".join(sorted(set(map(str, missing)))))

    tmp = tempfile.mkdtemp(prefix="reel_")
    ctx = dict(W=W, H=H, tmp=tmp, br=br, enc=enc, clipVol=float(P.get("audio", {}).get("clipVol", 1)))
    try:
        segs = []
        for i, c in enumerate(clips):
            nxt = clips[i + 1].get("trans") if i + 1 < len(clips) else None
            print(f"Plan {i + 1}/{len(clips)} · {c['kind']} · {float(c['dur']):.2f} s")
            segs.append(render_segment(i, c, nxt, ctx))
        starts, s = [], 0.0
        for c in clips:
            starts.append(s)
            s += float(c["dur"])
        T = s

        # 1) image : chaîne de xfade (le plan précédent est figé pendant la transition)
        cmd = ["ffmpeg", "-y", "-v", "error"]
        for v, _ in segs:
            cmd += ["-i", v]
        fc, lab = [], "[0:v]"
        for i in range(1, len(segs)):
            tr = clips[i].get("trans") or "cut"
            out = f"[x{i}]"
            if tr == "cut":
                fc.append(f"{lab}[{i}:v]concat=n=2:v=1:a=0{out}")
            else:
                fc.append(f"{lab}[{i}:v]xfade=transition={XFADE.get(tr, 'fade')}:duration={TD}:offset={starts[i]:.3f}{out}")
            lab = out
        base = os.path.join(tmp, "base.mp4")
        if fc:
            cmd += ["-filter_complex", ";".join(fc), "-map", lab]
        else:
            cmd += ["-map", "0:v"]
        run(cmd + ["-t", f"{T:.3f}", "-c:v", "libx264", "-preset", enc["seg_preset"], "-crf", "12", base])

        # 2) son des plans
        with open(os.path.join(tmp, "a.txt"), "w") as f:
            for _, aw in segs:
                f.write(f"file '{aw}'\n")
        clip_audio = os.path.join(tmp, "clips.wav")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "a.txt"), clip_audio])

        # 3) calques texte + signature + barre de progression, musique, encodage final
        inputs, filt = ["-i", base, "-i", clip_audio], []
        k = 2
        cur = "[0:v]"
        layers = []
        opt = P.get("opt", {})
        if opt.get("mark", True):
            mp = os.path.join(tmp, "mark.png")
            mark_png(opt.get("markText") or br["mark"], W, H, mp)
            layers.append((mp, 0, T, False))
        for n, x in enumerate(P.get("texts", [])):
            st, du = float(x["start"]), float(x["dur"])
            if st >= T:
                continue
            du = min(du, T - st)
            if x.get("style") == "sub":
                words = str(x.get("text", "")).split()
                for wi in range(max(1, len(words))):
                    p = os.path.join(tmp, f"t{n:03d}_{wi:02d}.png")
                    text_png(x, br, W, H, p, cur_word=wi)
                    a0 = st + du * wi / max(1, len(words))
                    layers.append((p, a0, du / max(1, len(words)), False))
            else:
                p = os.path.join(tmp, f"t{n:03d}.png")
                text_png(x, br, W, H, p)
                layers.append((p, st, du, (x.get("anim") or "pop") != "none"))
        for p, st, du, fade in layers:
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{T:.3f}", "-i", p]
            chain = f"[{k}:v]format=rgba"
            if fade:
                chain += f",fade=t=in:st={st:.3f}:d={ANIM_IN}:alpha=1,fade=t=out:st={max(st, st + du - 0.18):.3f}:d=0.18:alpha=1"
            filt.append(f"{chain}[l{k}]")
            filt.append(f"{cur}[l{k}]overlay=0:0:enable='between(t,{st:.3f},{st + du:.3f})'[o{k}]")
            cur = f"[o{k}]"
            k += 1
        if opt.get("progress", True):
            bh = max(4, int(10 * min(W, H) / 1080))
            filt.append(f"color=c=white@0.18:s={W}x{bh}:r={FPS}:d={T:.3f}[pb0]")
            filt.append(f"color=c={br['acc']}:s={W}x{bh}:r={FPS}:d={T:.3f}[pb1]")
            filt.append(f"{cur}[pb0]overlay=0:{H - bh}[pa]")
            filt.append(f"[pa][pb1]overlay=x='-{W}+{W}*t/{T:.3f}':y={H - bh}[pv]")
            cur = "[pv]"
        au = P.get("audio", {})
        music = a.music or find_media(au.get("name"), a.media) if (a.music or au.get("name")) else None
        if music:
            inputs += ["-i", music]
            off = float(au.get("offset") or 0)
            fin, fout, vol = float(au.get("fin") or 0), float(au.get("fout") or 0), float(au.get("vol", 0.8))
            m = f"[{k}:a]aresample=48000"
            if off < 0:
                m += f",atrim=start={-off:.3f},asetpts=PTS-STARTPTS"
            elif off > 0:
                m += f",adelay={int(off * 1000)}:all=1"
            m += f",volume={vol}"
            if fin > 0:
                m += f",afade=t=in:st={max(0, off):.3f}:d={fin}"
            if fout > 0:
                m += f",afade=t=out:st={max(0, T - fout):.3f}:d={fout}"
            m += f",apad,atrim=duration={T:.3f}[mu]"
            filt.append(m)
            filt.append("[1:a][mu]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
            amap = "[aout]"
        else:
            amap = "1:a"
        cmd = ["ffmpeg", "-y", "-v", "error", *inputs]
        if filt:
            cmd += ["-filter_complex", ";".join(filt), "-map", cur]
        else:
            cmd += ["-map", "0:v"]
        cmd += ["-map", amap, "-t", f"{T:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", enc["preset"],
                "-crf", enc["crf"], "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
                "-ar", "48000", "-movflags", "+faststart", a.out]
        print("Assemblage final…")
        run(cmd)
        d, _ = probe(a.out)
        print(f"OK → {a.out} · {W}x{H} · {d:.1f} s · {os.path.getsize(a.out) / 1048576:.1f} Mo")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
