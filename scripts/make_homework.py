"""The picture at the top of the README: accuracy on trained lists against unseen lists.

    pip install pillow numpy
    python scripts/make_homework.py render   # writes media/homework.webp and .mp4 (needs ffmpeg)

Every number is read from docs/training-run.txt. Fonts are the macOS ones named in visual_kit.py."""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from visual_kit import *  # noqa: E402, F403

LOG = (ROOT / "docs" / "training-run.txt").read_text()
ROWS = re.findall(r"epoch +(\d+) \| train loss [\d.]+ acc ([\d.]+) \| val loss [\d.]+ acc ([\d.]+)", LOG)
PLANNED = int(re.search(r"after epoch \d+ of (\d+)", LOG).group(1))
HOME = [float(r[1]) for r in ROWS]
EXAM = [float(r[2]) for r in ROWS]
N = len(ROWS)
assert [int(r[0]) for r in ROWS] == list(range(1, N + 1))

X0, X1, Y0, Y1 = 130, 950, 590, 200      # plot box; Y0 is 40%, Y1 is 100%
END = 11.0


def px(i):
    return X0 + (X1 - X0) * i / (N - 1)


def py(v):
    return Y0 + (Y1 - Y0) * (v - 0.4) / 0.6


def words(s, x, y, text, size, color=INK, bold=False, anchor="la", a=1.0):
    if a > 0.02:
        s.text(x, y, text, size, mix(BG, color, min(a, 1)), bold, anchor=anchor)


def draw(s, t):
    a = 1 - ramp(t, END - 0.35, END)
    home, exam = f"{HOME[-1]:.1%}", f"{EXAM[-1]:.0%}"
    words(s, 640, 68, f"it got {home} on the homework and {exam} on the exam", 46, bold=True,
          anchor="mm", a=a)
    words(s, 640, 128, "the question: is a list's first number bigger than its last?", 30, MUTED,
          anchor="mm", a=a)
    for v in (0.75, 1.0):
        s.line([(X0, py(v)), (X1, py(v))], LINE, 1)
        s.text(X0 - 16, py(v), f"{v:.0%}", 26, MUTED, anchor="rm")
    for x in range(X0, X1, 24):
        s.line([(x, py(0.5)), (min(x + 13, X1), py(0.5))], MUTED, 3)
    s.text(X0 - 16, py(0.5), "50%", 26, MUTED, anchor="rm")
    s.text(X1, py(0.5) + 30, "just guessing", 28, MUTED, anchor="rm")
    s.text(X0, 628, "round 1", 26, MUTED, anchor="lm")
    s.text(X1, 628, f"round {N} of practice", 26, MUTED, anchor="rm")

    # the first five rounds are flat guessing, so they go by quickly
    k = float(np.interp(t, [0.0, 0.9, 7.2], [0.6, 5, N - 1]))
    j = min(int(k), N - 2)
    f = k - j
    tips = []
    for values, color, square in ((HOME, BLUE, False), (EXAM, ORANGE, True)):
        tip = (px(k), py(values[j] + (values[j + 1] - values[j]) * f))
        pts = [(px(i), py(values[i])) for i in range(j + 1)] + [tip]
        s.line(pts, color, 6, a)
        if square:
            s.rect(tip[0] - 10, tip[1] - 10, 20, 20, color, 3, a)
        else:
            s.dot(*tip, 12, color, a)
        tips.append((tip, values[j + 1] if f > 0.5 else values[j], color, square))

    show = ramp(t, 1.2, 1.7) * a
    hy = min(tips[0][0][1], tips[1][0][1] - 150)
    ey = max(tips[1][0][1], hy + 150)
    for (tip, value, color, square), y, name, what, fmt in (
        (tips[0], hy, "homework", "lists it trained on", ".1%"),
        (tips[1], ey, "exam", "lists it never saw", ".0%"),
    ):
        x = tip[0] + 34
        if show > 0.02:
            if square:
                s.rect(x, y - 36, 18, 18, color, 3, show)
            else:
                s.dot(x + 9, y - 27, 10, color, show)
        words(s, x + 30, y - 27, name, 32, bold=True, anchor="lm", a=show)
        words(s, x, y + 18, format(value, fmt), 56, bold=True, anchor="lm", a=show)
        words(s, x, y + 63, what, 26, MUTED, anchor="lm", a=show)

    words(s, px(20), py(0.82), "it mostly memorised.", 40, YELLOW, True, "mm", ramp(t, 7.8, 8.3) * a)
    s.note(f"one run, made-up data, stopped at round {N} of {PLANNED}. from docs/training-run.txt")


if __name__ == "__main__":
    main(draw, seconds=END, name="homework", out=ROOT / "media",
         sounds=[(0.9 + i * 0.45, "tick") for i in range(14)] + [(7.8, "bell")])
