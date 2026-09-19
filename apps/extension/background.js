/* VibeSearch extension service worker (spec §64 — Phase 2).
 *
 * - Right-click an image → "Search similar UI" uploads it to the API and
 *   opens the results page (?queryId= deep link, rendered by apps/web).
 * - "Capture element…" injects an element picker; the chosen element is
 *   screenshotted, cropped offscreen, uploaded, and opened the same way.
 */

const DEFAULTS = { apiBase: "http://localhost:8000", webOrigin: "http://localhost:3000" };

async function settings() {
  const stored = await chrome.storage.sync.get(DEFAULTS);
  return { ...DEFAULTS, ...stored };
}

async function uploadScreenshot(blob, text = "") {
  const { apiBase } = await settings();
  const form = new FormData();
  form.append("file", blob, "element.png");
  form.append("text", text);
  form.append("top_k", "20");
  const res = await fetch(`${apiBase}/api/v1/search/image`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`API error (${res.status}) — is VibeSearch running at ${apiBase}?`);
  return res.json();
}

async function openResults(queryId, mode = "image") {
  const { webOrigin } = await settings();
  await chrome.tabs.create({ url: `${webOrigin}/search?queryId=${encodeURIComponent(queryId)}&mode=${mode}` });
}

async function cropToRect(dataUrl, rect, dpr) {
  const raw = await (await fetch(dataUrl)).blob();
  const bitmap = await createImageBitmap(raw);
  const sx = Math.max(0, Math.round(rect.x * dpr));
  const sy = Math.max(0, Math.round(rect.y * dpr));
  const sw = Math.min(bitmap.width - sx, Math.round(rect.w * dpr));
  const sh = Math.min(bitmap.height - sy, Math.round(rect.h * dpr));
  const canvas = new OffscreenCanvas(sw, sh);
  canvas.getContext("2d").drawImage(bitmap, sx, sy, sw, sh, 0, 0, sw, sh);
  return canvas.convertToBlob({ type: "image/png" });
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({ id: "vs-image", title: "Search similar UI", contexts: ["image"] });
  chrome.contextMenus.create({ id: "vs-pick", title: "Capture element…", contexts: ["all"] });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  try {
    if (info.menuItemId === "vs-image" && info.srcUrl) {
      const blob = await (await fetch(info.srcUrl)).blob();
      const res = await uploadScreenshot(blob);
      await openResults(res.query_id, "image");
    } else if (info.menuItemId === "vs-pick" && tab?.id) {
      await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ["picker.js"] });
    }
  } catch (err) {
    console.error("[vibesearch]", err);
  }
});

chrome.runtime.onMessage.addListener((msg, sender) => {
  (async () => {
    if (msg?.type !== "VS_ELEMENT_PICKED" || !sender.tab) return;
    const dataUrl = await chrome.tabs.captureVisibleTab(sender.tab.windowId, { format: "png" });
    const blob = await cropToRect(dataUrl, msg.rect, msg.dpr || 1);
    const res = await uploadScreenshot(blob);
    await openResults(res.query_id, "image");
  })().catch((err) => console.error("[vibesearch]", err));
});
