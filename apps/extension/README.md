# VibeSearch Extension (Phase 2, spec §64)

Right-click any image → **Search similar UI**. Right-click anywhere →
**Capture element…**, then click the element to screenshot just that part.
Both upload to the API and open results in the web app (`?queryId=` link).

## Install (Chrome / Edge, unpacked)

1. Start the stack: `pnpm dev` (API `:8000`, web `:3000`).
2. Open `chrome://extensions`, enable **Developer mode**.
3. **Load unpacked** → select `apps/extension/`.
4. Pin VibeSearch; set API/web origins in the popup if not on localhost.

No build step — plain MV3 (`manifest.json` + `background.js` + `picker.js` + popup).
