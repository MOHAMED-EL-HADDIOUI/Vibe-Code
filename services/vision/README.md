# service: vision

Implementation: `apps/api/app/providers/` (`VisionProvider`, `MockVisionProvider`,
`OpenAICompatibleVision`) + `apps/api/app/services/imageproc.py`.

Pluggable VLM abstraction (spec §6): local HF / OpenAI-compatible / Qwen-VL /
SigLIP / CLIP behind one interface. Emits `UIAnalysis` JSON (spec §7) and
region proposals (spec §8).
