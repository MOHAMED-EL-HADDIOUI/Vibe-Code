# service: visual-eval

Implementation: `apps/api/app/services/visual_eval.py` + `POST /api/v1/evaluate`.

Compares target vs rendered screenshots (SSIM + pixel + CLIP-cosine proxy →
`visual_score`), gates the generation loop at `VISUAL_SCORE_THRESHOLD`
(spec §25).
