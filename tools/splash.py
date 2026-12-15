"""Draws the boot splash's pictures: vukery's loading screen, "vuk", its cursor and the words
under it, as vukery's media controller draws them (vukery/mc/app.py, _waiting_screen).

    uv run --with pillow tools/splash.py VUK_LOGO_TTF DEJAVU_SANS_TTF

VUK_LOGO_TTF is vukery's vukery/mc/fonts/vuk-logo.ttf; DEJAVU_SANS_TTF is the plain font the
words are in on vukery-os (fonts-dejavu-core). Each picture is drawn turned every way the screen
can be mounted. It prints the sizes vukery.script needs.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SYSTEM = Path(__file__).parent.parent / "mkosi.images/system/mkosi.extra"
THEME = SYSTEM / "usr/share/plymouth/themes/vukery"
LOGO, LOGO_SIZE, LOGO_COLOR = "vuk", 480, (244, 241, 234)
WORDS, WORDS_SIZE, WORDS_COLOR = "brace for vukery…", 160, (212, 209, 202)
CURSOR_COLOR = (182, 243, 92)
# xrandr's names, and PIL's turn for each (counterclockwise degrees)
TURNS = {"normal": 0, "inverted": 180, "left": 90, "right": -90}


def line(text, font_file, size, color):
    """The text on a line as tall as the font's, with its baseline at the font's ascent:
    where pyglet puts a label's top and baseline."""
    font = ImageFont.truetype(font_file, size)
    ascent, descent = font.getmetrics()
    width = round(font.getlength(text))

    picture = Image.new("RGBA", (width, ascent + descent), (0, 0, 0, 0))
    ImageDraw.Draw(picture).text((0, ascent), text, font=font, fill=color, anchor="ls")

    return picture, ascent


def save(name, picture):
    for way, turn in TURNS.items():
        picture.rotate(turn, expand=True).save(THEME / f"{name}-{way}.png", optimize=True)


def main(logo_font, words_font):
    logo, logo_ascent = line(LOGO, logo_font, LOGO_SIZE, LOGO_COLOR)
    words, _ = line(WORDS, words_font, WORDS_SIZE, WORDS_COLOR)
    save("logo", logo)
    save("words", words)
    Image.new("RGBA", (8, 8), CURSOR_COLOR).save(THEME / "cursor.png")

    print(f"logo: {LOGO_SIZE} px, {logo.width} x {logo.height}, ascent {logo_ascent}")
    print(f"words: {WORDS_SIZE} px, {words.width} x {words.height}")


if __name__ == "__main__":
    main(*sys.argv[1:])
