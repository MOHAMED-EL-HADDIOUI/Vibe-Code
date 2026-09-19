"""Visual validation loop (§25): target vs generated → SSIM/pixel/CLIP-cosmetic
visual_score in [0,1]. Optional scikit-image SSIM; pure-numpy fallback."""

from __future__ import annotations

import io

import numpy as np
from PIL import Image


def _load_small(data: bytes, size: tuple[int, int] = (256, 256)) -> np.ndarray:
    img = Image.open(io.BytesIO(data)).convert("RGB").resize(size)
    return np.asarray(img, dtype=float) / 255.0


def pixel_score(a: np.ndarray, b: np.ndarray) -> float:
    mae = float(np.mean(np.abs(a - b)))
    return round(max(0.0, 1.0 - mae * 2.5), 4)


def ssim_score(a: np.ndarray, b: np.ndarray) -> float:
    try:
        from skimage.metrics import structural_similarity as ssim  # type: ignore

        vals = [float(ssim(a[:, :, c], b[:, :, c], data_range=1.0)) for c in range(3)]
        return round(float(np.mean(vals)), 4)
    except Exception:
        # Fallback: luminance correlation as structural proxy.
        la = a.mean(axis=2).ravel()
        lb = b.mean(axis=2).ravel()
        if la.std() == 0 or lb.std() == 0:
            return 1.0 if np.allclose(la, lb) else 0.0
        corr = float(np.corrcoef(la, lb)[0, 1])
        return round(max(0.0, corr), 4)


def clip_cosine_proxy(a: np.ndarray, b: np.ndarray) -> float:
    """Color-histogram cosine as a cheap CLIP-similarity stand-in."""
    ha, _ = np.histogramdd(a.reshape(-1, 3), bins=(8, 8, 8), range=((0, 1), (0, 1), (0, 1)))
    hb, _ = np.histogramdd(b.reshape(-1, 3), bins=(8, 8, 8), range=((0, 1), (0, 1), (0, 1)))
    denom = (np.linalg.norm(ha) * np.linalg.norm(hb)) or 1.0
    return round(float(np.dot(ha.ravel(), hb.ravel()) / denom), 4)


def evaluate_pair(target: bytes, candidate: bytes) -> dict:
    a = _load_small(target)
    b = _load_small(candidate)
    px, ss, cc = pixel_score(a, b), ssim_score(a, b), clip_cosine_proxy(a, b)
    visual = round(0.4 * ss + 0.35 * px + 0.25 * cc, 4)
    return {"pixel": px, "ssim": ss, "clip_similarity": cc, "visual_score": visual}
