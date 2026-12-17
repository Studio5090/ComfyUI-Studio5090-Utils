# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Alan Rosenfeld
# Studio5090 - see LICENSE at the repository root for full terms.
# Provided "AS IS", without warranty of any kind.
"""
Studio5090 Letterbox (v1.7.61)
Designed by Alan Rosenfeld + Claude (Anthropic), 2026.

Paints black letterbox bars over the top and bottom of an image, or of every
frame in a batch, for a widescreen aspect ratio inside the same frame.

  * Cover: the bars sit over the picture.  The image keeps its size and is
    not shrunk or cropped.
  * The bars are worked out from the image width, so any resolution works.
    At 1536 x 864, 2.39:1 gives 111 pixel bars and a 642 pixel picture.
  * The bars are always equal top and bottom.
  * NONE passes the image through untouched.  So does any image that is
    already as wide as the chosen ratio.
"""

NONE = "NONE"

# Label shown in the dropdown -> aspect ratio.
RATIOS = {
    "1.85:1 Theatrical Flat": 1.85,
    "1.90:1 DCI / Digital IMAX": 1.90,
    "2.00:1 Univisium": 2.00,
    "2.20:1 70mm": 2.20,
    "2.35:1 Classic Scope": 2.35,
    "2.39:1 Scope": 2.39,
    "2.55:1 Original CinemaScope": 2.55,
    "2.76:1 Ultra Panavision 70": 2.76,
}


def bar_height(width, height, ratio):
    """Pixels of black bar at the top, and the same at the bottom."""
    bar = int(round((height - width / ratio) / 2.0))
    return max(0, min(bar, height // 2))


class Studio5090Letterbox:

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "aspect_ratio": ([NONE] + list(RATIOS.keys()), {
                    "default": NONE,
                    "tooltip": "Black bars over the top and bottom for this widescreen ratio.  "
                               "NONE passes the image through untouched."}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "letterbox"
    CATEGORY = "Studio5090/Image"

    def letterbox(self, image, aspect_ratio):
        ratio = RATIOS.get(aspect_ratio)
        if ratio is None:
            return (image,)
        height, width = int(image.shape[1]), int(image.shape[2])
        bar = bar_height(width, height, ratio)
        if bar <= 0:
            return (image,)
        out = image.clone()
        channels = out.shape[3]
        for rows in (slice(0, bar), slice(height - bar, height)):
            out[:, rows, :, :min(channels, 3)] = 0.0
            if channels == 4:
                out[:, rows, :, 3] = 1.0
        print(f"[Studio5090 Letterbox] {aspect_ratio}: {bar} px bars on {width}x{height}, "
              f"picture {height - 2 * bar} px tall, {out.shape[0]} frame(s)")
        return (out,)


NODE_CLASS_MAPPINGS = {"Studio5090Letterbox": Studio5090Letterbox}
NODE_DISPLAY_NAME_MAPPINGS = {"Studio5090Letterbox": "Studio5090 Letterbox"}
