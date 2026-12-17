"""Render the editable tachometer and pedal bars for one shot into Revision/."""

from pathlib import Path
import json
from math import cos, radians, sin
import os
import subprocess as sp
import sys
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

base = Path(__file__).resolve().parent
fonts = Path(
    os.environ.get(
        "STUDIO_FONTS",
        Path(os.environ.get("LOCALAPPDATA", ".")) / "Microsoft/Windows/Fonts",
    )
)


@lru_cache(maxsize=150)
def font(n, style="b"):
    return ImageFont.truetype(
        str(
            fonts
            / ("Recipekorea 레코체 FONT.ttf" if style == "r" else "NotoSansKR-Bold.otf")
        ),
        int(n),
    )


W = "#F4F7FF"
lime = "#bffa5d"
aqua = "#60ecdc"
orange = "#ff9c4c"
red = "#ff395b"
silver = "#a9b6ca"
blue = "#85aeff"
ink = "#0c1628"
mute = "#31415c"
coral = "#ff7058"


def txt(d, x, y, s, n, color=W, anchor="lm", style="b", stroke=0):
    d.text(
        (x, y),
        s,
        font=font(n, style),
        fill=color,
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill="#040a14",
    )


def card(w, h):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(
        (1, 1, w - 2, h - 2),
        radius=26,
        fill=(6, 15, 30, 238),
        outline=(96, 120, 147, 235),
        width=3,
    )
    return im, d


inputs = json.loads((base / "inputs.json").read_text("utf8"))
meters = json.loads((base / "meters.json").read_text("utf8"))


def circ(d, x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def arc(d, x, y, r, a, b, c, w):
    d.arc((x - r, y - r, x + r, y + r), a, b, fill=c, width=w)


def line(d, pts, c, width=5):
    d.line(pts, fill=c, width=width, joint="curve")


def dial(d, x, y, r, gear, amount, col, goal=None, special=False):
    def dot(a, l):
        return (int(x + r * l * cos(radians(a))), int(y + r * l * sin(radians(a))))

    a = 148
    end = 392
    arc(d, x, y, r, a, end, mute, int(r * 0.059))
    arc(d, x, y, r, 349, end, red, int(r * 0.069))
    for n in range(49):
        z = a + (end - a) * n / 48
        line(
            d,
            [dot(z, 0.89 if n % 4 else 0.818), dot(z, 0.925)],
            (red if z >= 349 else W if n % 4 == 0 else silver),
            max(2, round(r * 0.013)),
        )
    if goal is not None:
        z = a + 244 * goal
        line(d, [dot(z, 0.81), dot(z, 1.05)], lime, round(r * 0.028))
    if amount is not None:
        z = a + (end - a) * amount
        arc(d, x, y, r, a, z, col, int(r * 0.057))
        d.polygon(
            [dot(z, 0.865), dot(z + 90, 0.052), dot(z + 180, 0.13), dot(z - 90, 0.052)],
            fill=col,
        )
    else:
        txt(d, x, y - r * 0.23, "?", r * 0.6, silver, "mm", "r")
    circ(d, x, y, 0.088 * r, mute)
    circ(d, x, y, 0.044 * r, W)
    txt(d, x, y + r * 0.25, gear, r * 0.233, W, "mm", "r")
    txt(d, x, y + r * 0.515, "RPM", r * 0.124, silver, "mm")


def frame(i, n):
    im, d = card(1220, 500)
    offset = len(inputs[i]) - len(meters[i])
    c, b, g, _ = inputs[i][offset + n]
    rpm, goal, gear = meters[i][n]
    dial(d, 258, 264, 194, gear, rpm, W, goal)
    for j, (s, val, col) in enumerate(
        [("클러치", c, blue), ("브레이크", b, lime), ("액셀", g, aqua)]
    ):
        y = 130 + 120 * j
        txt(d, 511, y, s, 43, W)
        line(d, [(714, y), (1155, y)], mute, 21)
        if val > 0.003:
            line(d, [(714, y), (714 + 441 * val, y)], col, 21)
    return im


def render(shot):
    dst = base / "Revision" / f"{shot}_Controls.mov"
    if dst.exists():
        raise FileExistsError(dst)
    dst.parent.mkdir(exist_ok=True)
    first = frame(shot, 0)
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        "1220x500",
        "-framerate",
        "60",
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:in_range=full:out_range=limited,format=yuva444p10le",
        "-c:v",
        "prores_ks",
        "-profile:v",
        "4",
        "-alpha_bits",
        "8",
        "-qscale:v",
        "5",
        "-vendor",
        "apl0",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-video_track_timescale",
        "60000",
        str(dst),
    ]
    with sp.Popen(args, stdin=sp.PIPE) as pipe:
        pipe.stdin.write(first.tobytes())
        for n in range(1, len(meters[shot])):
            pipe.stdin.write(frame(shot, n).tobytes())
    if pipe.returncode:
        raise RuntimeError("FFmpeg failed")
    print(dst, len(meters[shot]), "frames")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python gauge.py 31 [32 ...]")
    for shot in sys.argv[1:]:
        render(shot)
