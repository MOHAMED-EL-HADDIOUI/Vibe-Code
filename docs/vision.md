# Vision

`VisionProvider.analyze(image) -> UIAnalysis` (spec §7 schema: page_type,
layout, components[], style, colors, typography, spacing). Providers:
`mock` (deterministic heuristics, default), `openai-compatible` (VLM JSON
mode, e.g. Qwen-VL class), future: local SigLIP/CLIP + HF models.

Segmentation (`imageproc.segment_regions`): page → navbar/hero/content/footer
bands with bboxes today; swap in a learned segmenter behind the same contract
for component-level search (§8-9).
