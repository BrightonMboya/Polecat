#!/usr/bin/env python3
"""
Cuts homepage card frames out of photographs in public/images/ or
scripts/card-sources/ (sources no page shows whole): the
3:4 portraits for the "Every safari has its own story" carousel
(src/components/Experiences.astro), and the "What kind of safari speaks to
you?" frames (src/components/TravelStyles.astro) that are not used whole.

    python3 scripts/experience-cards.py            # every card
    python3 scripts/experience-cards.py exp-solo   # just the ones named

Each card is cropped around `focus` — where the subject sits across the
source, from 0 (left edge) to 1 (right edge) — to the card's aspect ratio,
and written once at `MAX_WIDTH` or as wide as the source allows. A portrait
cut from a landscape frame 900–1300px tall is 555–960px wide: enough for a
card that renders at about 300px, not enough to be worth a second size.

Neither are style-migration and style-fly-in.

After changing a source or a focus, re-run scripts/style-card-scrim.py (with
`--experiences` for the carousel) and copy the worst case into the gradient
in the component.
"""

import sys
from pathlib import Path

from PIL import Image

IMAGES = Path(__file__).resolve().parent.parent / 'public' / 'images'
# Full-size photographs that only exist to be cut into cards. They live
# outside public/ so they are not deployed: no page shows them whole.
SOURCES = Path(__file__).resolve().parent / 'card-sources'

# WebP quality. 72 is about a fifth smaller than 80 with no difference
# visible on a phone or a laptop; the scrim darkens most of each card anyway.
QUALITY = 72

# output name: (source, focus, width:height)
CARDS = {
    # Carousel — who is travelling.
    # Four friends in camp chairs set in the shallows of a green-season river.
    'exp-friends': ('green-season-river-chairs-1400.webp', 0.5, 3 / 4),
    # A traveller with a coffee on the veranda of her tent, looking out over
    # the plains, from the client (2026-12-16). Cut on her and the coffee
    # press on the side table.
    'exp-solo': ('solo-tent-coffee-1920.webp', 0.55, 3 / 4),
    # A family beside their open safari vehicle under a lone acacia, from the
    # client (2026-12-16). The source here already has the top 15% of sky
    # trimmed off, so the family sits higher in the card and clear of more
    # of the caption band; the cut takes the vehicle and the family whole.
    'exp-family': ('family-vehicle-acacia-2400.webp', 0.27, 3 / 4),
    # A couple holding hands at a table laid on the open plains at sunset,
    # from the client (2026-12-16). The source is 2:3, so the cut only trims
    # sky and grass off the top and bottom.
    'exp-honeymoon': ('honeymoon-plains-dinner-1280.webp', 0.5, 3 / 4),
    # Kinds of safari — the first three slots are portrait, the last two 3:2.
    # Guests at breakfast on a lodge deck watching a family of elephant, from
    # the client (2026-12-16). Cut on the right-hand guest and the herd, so
    # nobody at the table is cut in half.
    'style-big-five': ('elephant-breakfast-deck-1920.webp', 0.62, 3 / 4),
    # A woman sunbathing in the shallows on white sand, from the client
    # (2026-12-16). Already 3:4, so it is only resized. It replaced the Tulia
    # beach path, which is why `load` can still fetch BEACH_SOURCE.
    'style-safari-beach': ('beach-shallows-sunbather-1500.webp', 0.5, 3 / 4),
    # Five travellers outside a thatched mud-brick house on a village visit,
    # from the client (2026-12-16). The source is 4:3, so the cut takes a
    # strip off the top and bottom and keeps the full width.
    'style-adventure-culture': ('village-visit-group-2048.webp', 0.5, 3 / 2),
}

# The landscape cards fill half of a 72rem grid, about 570px, so 1200px
# covers a 2x screen. 1400 cost a third more bytes for pixels never shown.
MAX_WIDTH = {3 / 4: 900, 3 / 2: 1200}

BEACH_SOURCE = (
    'https://assets.makisala.com/accommodations/2c111934-4dbe-46d4-b0cf-e53c0cc1e32e/9.jpg'
)


def load(source):
    if source == 'tulia-beach-path':
        from io import BytesIO
        from urllib.request import Request, urlopen

        # The bucket refuses urllib's default user agent.
        request = Request(BEACH_SOURCE, headers={'User-Agent': 'Mozilla/5.0'})
        return Image.open(BytesIO(urlopen(request).read()))
    path = SOURCES / source
    return Image.open(path if path.exists() else IMAGES / source)


def crop(im, focus, ratio):
    if im.width / im.height > ratio:
        width = round(im.height * ratio)
        left = min(max(round(im.width * focus - width / 2), 0), im.width - width)
        return im.crop((left, 0, left + width, im.height))
    height = round(im.width / ratio)
    top = (im.height - height) // 2
    return im.crop((0, top, im.width, top + height))


def main():
    wanted = sys.argv[1:] or list(CARDS)
    for name in wanted:
        source, focus, ratio = CARDS[name]
        frame = crop(load(source).convert('RGB'), focus, ratio)
        width = min(MAX_WIDTH[ratio], frame.width)
        height = round(width / ratio)
        out = IMAGES / f'{name}.webp'
        frame.resize((width, height), Image.LANCZOS).save(out, quality=QUALITY, method=6)
        print(f'{out.name}  {width}x{height}  {out.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()
