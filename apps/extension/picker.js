/* Element picker content script: hover highlights, click selects, Esc cancels. */
(() => {
  if (window.__vsPicking) return;
  window.__vsPicking = true;

  const box = document.createElement("div");
  Object.assign(box.style, {
    position: "fixed", zIndex: "2147483647", pointerEvents: "none",
    border: "2px solid #8b5cf6", background: "rgba(139,92,246,.15)", display: "none",
  });
  document.documentElement.appendChild(box);

  function onMove(e) {
    const el = document.elementFromPoint(e.clientX, e.clientY);
    if (!el || el === box) return;
    const r = el.getBoundingClientRect();
    Object.assign(box.style, {
      display: "block", left: `${r.x}px`, top: `${r.y}px`,
      width: `${r.width}px`, height: `${r.height}px`,
    });
    box.dataset.rect = JSON.stringify({ x: r.x, y: r.y, w: r.width, h: r.height });
  }

  function done(rect) {
    cleanup();
    if (rect) {
      chrome.runtime.sendMessage({ type: "VS_ELEMENT_PICKED", rect, dpr: window.devicePixelRatio || 1 });
    }
  }

  function onClick(e) {
    e.preventDefault();
    e.stopPropagation();
    done(box.dataset.rect ? JSON.parse(box.dataset.rect) : null);
  }

  function onKey(e) {
    if (e.key === "Escape") done(null);
  }

  function cleanup() {
    window.__vsPicking = false;
    box.remove();
    document.removeEventListener("mousemove", onMove, true);
    document.removeEventListener("click", onClick, true);
    document.removeEventListener("keydown", onKey, true);
  }

  document.addEventListener("mousemove", onMove, true);
  document.addEventListener("click", onClick, true);
  document.addEventListener("keydown", onKey, true);
})();
