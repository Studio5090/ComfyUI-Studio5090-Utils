# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Alan Rosenfeld
# Studio5090 - see LICENSE at the repository root for full terms.
# Provided "AS IS", without warranty of any kind.
"""
Studio5090 Motion Blur (v1.7.65)
Designed by Alan Rosenfeld + Claude (Anthropic), 2026.

GIMP-style motion blur for an image or a whole batch of frames, so a frame
can be given speed without a trip out to GIMP and back.

  Linear  Streaks in one direction.  Length in pixels, angle in degrees
          (0 is horizontal, 90 is vertical, 45 a diagonal sword swing).
          Like GIMP Filters > Blur > Motion Blur > Linear.
  Zoom    Streaks radiating from a centre point.  The centre stays sharp and
          the blur grows toward the edges.  Amount 0 to 1, like GIMP's zoom
          blurring factor, with an adjustable centre (0.5, 0.5 is the middle).

How it works: the blur is an average of many shifted (Linear) or scaled (Zoom)
copies of the image.  Linear uses about one copy per pixel of length.  For
Zoom, each pass averages the image with one scaled copy of itself, so
`quality` passes give 2^quality evenly spread copies.  Quality 8 = 256 copies.

Frames are processed a few at a time on the graphics card, so a long 2K batch
does not have to fit in VRAM at once.  Images keep their size.
"""

import math

import torch
import torch.nn.functional as F

LINEAR = "Linear"
ZOOM = "Zoom"


def _device():
    try:
        import comfy.model_management as mm
        return mm.get_torch_device()
    except Exception:
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _base_grid(n, h, w, device):
    ys = torch.linspace(-1.0, 1.0, h, device=device)
    xs = torch.linspace(-1.0, 1.0, w, device=device)
    gy, gx = torch.meshgrid(ys, xs, indexing="ij")
    return torch.stack((gx, gy), dim=-1).unsqueeze(0).expand(n, h, w, 2)


def _sample(img, grid):
    return F.grid_sample(img, grid, mode="bilinear", padding_mode="border", align_corners=True)


def _linear(img, length, angle, passes):
    """Box blur of `length` pixels along `angle`, centred on each pixel."""
    n, _, h, w = img.shape
    if length <= 0.0:
        return img
    rad = math.radians(angle)
    # Pixel step -> normalised grid units (align_corners=True: 2 / (size - 1)).
    ux = math.cos(rad) * 2.0 / max(w - 1, 1)
    uy = -math.sin(rad) * 2.0 / max(h - 1, 1)   # positive angle points up, like GIMP
    base = _base_grid(n, h, w, img.device)
    # Evenly spaced copies across [-length/2, +length/2], about one per pixel
    # of length (at most 2^passes), so the streak is exactly `length` long.
    taps = min(max(2, int(math.ceil(length)) + 1), 2 ** passes)
    out = torch.zeros_like(img)
    for k in range(taps):
        d = length * (k / (taps - 1) - 0.5)
        off = torch.tensor([ux * d, uy * d], device=img.device, dtype=img.dtype)
        out += _sample(img, base + off)
    return out / taps


def _zoom(img, amount, cx, cy, passes):
    """Average of copies scaled about (cx, cy), from 1x down to (1 - amount)x."""
    n, _, h, w = img.shape
    amount = max(0.0, min(float(amount), 0.95))
    if amount <= 0.0:
        return img
    centre = torch.tensor([cx * 2.0 - 1.0, cy * 2.0 - 1.0], device=img.device, dtype=img.dtype)
    base = _base_grid(n, h, w, img.device)
    rel = base - centre
    out = img
    # Taps spread geometrically from scale 1 to scale (1 - amount): each pass
    # averages the image with a copy sampled at the square root of the
    # remaining scale range, so 2^passes taps cover the whole range.
    # Pass j uses scale r^(1/2^j), so the taps run from 1 down to r = 1 - amount.
    s = math.sqrt(1.0 - amount)
    for _ in range(passes):
        out = 0.5 * (out + _sample(out, centre + rel * s))
        s = math.sqrt(s)
    return out


class Studio5090MotionBlur:

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "mode": ([LINEAR, ZOOM], {"default": LINEAR,
                         "tooltip": "Linear: streaks in one direction.  Zoom: streaks radiating from a centre point."}),
                "length": ("FLOAT", {"default": 5.0, "min": 0.0, "max": 500.0, "step": 0.5,
                           "tooltip": "Linear only.  Blur length in pixels."}),
                "angle": ("FLOAT", {"default": 0.0, "min": -180.0, "max": 180.0, "step": 1.0,
                          "tooltip": "Linear only.  0 is horizontal, 90 is vertical, 45 is diagonal."}),
                "zoom_amount": ("FLOAT", {"default": 0.05, "min": 0.0, "max": 0.95, "step": 0.01,
                                "tooltip": "Zoom only.  0 is no blur.  Like GIMP's zoom blurring factor."}),
                "center_x": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01,
                             "tooltip": "Zoom only.  Centre of the zoom, 0 is the left edge, 1 the right edge."}),
                "center_y": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01,
                             "tooltip": "Zoom only.  Centre of the zoom, 0 is the top edge, 1 the bottom edge."}),
                "quality": ("INT", {"default": 8, "min": 3, "max": 10,
                            "tooltip": "Smoothness of the streaks.  8 = 256 copies.  Higher is smoother but slower."}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "blur"
    CATEGORY = "Studio5090/Image"

    def blur(self, image, mode, length, angle, zoom_amount, center_x, center_y, quality):
        if (mode == LINEAR and length <= 0.0) or (mode == ZOOM and zoom_amount <= 0.0):
            return (image,)
        dev = _device()
        frames, h, w, c = image.shape
        # About 64 megapixels per chunk keeps a 2K batch well inside 8 GB.
        per = max(1, int(64_000_000 // max(1, h * w)))
        out = torch.empty_like(image)
        for i in range(0, frames, per):
            chunk = image[i:i + per].to(dev, dtype=torch.float32).permute(0, 3, 1, 2)
            if mode == LINEAR:
                res = _linear(chunk, float(length), float(angle), int(quality))
            else:
                res = _zoom(chunk, float(zoom_amount), float(center_x), float(center_y), int(quality))
            out[i:i + per] = res.permute(0, 2, 3, 1).clamp(0.0, 1.0).to(image.device, dtype=image.dtype)
        detail = (f"length {length:g}px, angle {angle:g}" if mode == LINEAR
                  else f"amount {zoom_amount:g}, centre {center_x:g},{center_y:g}")
        print(f"[Studio5090 Motion Blur] {mode}: {detail}, quality {quality}, {frames} frame(s) {w}x{h}")
        return (out,)


NODE_CLASS_MAPPINGS = {"Studio5090MotionBlur": Studio5090MotionBlur}
NODE_DISPLAY_NAME_MAPPINGS = {"Studio5090MotionBlur": "Studio5090 Motion Blur"}
