# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Alan Rosenfeld
# Studio5090 - see LICENSE at the repository root for full terms.
# Provided "AS IS", without warranty of any kind.
"""
Studio5090 Aspect Ratio (v1.7.62, v1.7.64, v1.7.68)
Designed by Alan Rosenfeld + Claude (Anthropic), 2026.

One dropdown, two INT outputs: the P1 width and height for a native
render.  Wire them into Empty LTXV Latent (and anywhere else that
needs the P1 size).  Each later phase doubles, so P4 is 8x these numbers.

  * Every size is a multiple of 32, which LTX needs.
  * No size goes over 61,440 pixels, the P1 budget found on the RTX 3070.
  * 16:9 is the Studio5090 standard, 320 x 192 (labelled NONE before
    v1.7.64; a saved workflow with NONE still works).
  * At this small size two pairs land on the same numbers:
    1.85 and 1.90 both give 288 x 160, 2.35 and 2.39 both give 384 x 160.
  * For FFLF on the 3070, 2.20:1 (352 x 160) is the tested sweet spot.
  * v1.7.68: 9:16 Vertical (192 x 320) is the 16:9 standard turned on its
    side, for phone and social video.  P3 is 768 x 1280.  For an exact
    1080 x 1920 delivery, trim about 6% off the sides in the edit.
  * v1.7.68: 4:3 TV (256 x 192) is exactly 4:3.  P3 is 1024 x 768.
  * These two are not in Studio5090 Letterbox, since bars on a vertical or
    4:3 frame make no sense.
"""

STANDARD = "16:9"
LEGACY_NONE = "NONE"   # the v1.7.62 label, still accepted

# Label -> (width, height) for P1.  The widescreen labels match
# Studio5090 Letterbox.
SIZES = {
    STANDARD: (320, 192),
    "9:16 Vertical": (192, 320),
    "4:3 TV": (256, 192),
    "1.85:1 Theatrical Flat": (288, 160),
    "1.90:1 DCI / Digital IMAX": (288, 160),
    "2.00:1 Univisium": (320, 160),
    "2.20:1 70mm": (352, 160),
    "2.35:1 Classic Scope": (384, 160),
    "2.39:1 Scope": (384, 160),
    "2.55:1 Original CinemaScope": (320, 128),
    "2.76:1 Ultra Panavision 70": (352, 128),
}

_TIP = "P1 width and height for a native render.  P4 is 8x.  " + "  ".join(
    f"{k} = {w}x{h} ({w / h:.2f}:1)." for k, (w, h) in SIZES.items())


class Studio5090AspectRatio:

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "aspect_ratio": (list(SIZES.keys()), {"default": STANDARD, "tooltip": _TIP}),
            }
        }

    RETURN_TYPES = ("INT", "INT")
    RETURN_NAMES = ("width", "height")
    FUNCTION = "size"
    CATEGORY = "Studio5090/Image"

    @classmethod
    def VALIDATE_INPUTS(cls, aspect_ratio):
        # Accept the old NONE label so workflows saved with v1.7.62 still run.
        if aspect_ratio in SIZES or aspect_ratio == LEGACY_NONE:
            return True
        return f"Unknown aspect ratio: {aspect_ratio}"

    def size(self, aspect_ratio):
        if aspect_ratio == LEGACY_NONE:
            aspect_ratio = STANDARD
        w, h = SIZES.get(aspect_ratio, SIZES[STANDARD])
        print(f"[Studio5090 Aspect Ratio] {aspect_ratio}: P1 {w}x{h} ({w / h:.2f}:1), P4 {w * 8}x{h * 8}")
        return (w, h)


NODE_CLASS_MAPPINGS = {"Studio5090AspectRatio": Studio5090AspectRatio}
NODE_DISPLAY_NAME_MAPPINGS = {"Studio5090AspectRatio": "Studio5090 Aspect Ratio"}
