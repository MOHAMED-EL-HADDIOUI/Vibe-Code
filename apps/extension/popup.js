/* Popup: text search shortcut + endpoint settings (chrome.storage.sync). */
const DEFAULTS = { apiBase: "http://localhost:8000", webOrigin: "http://localhost:3000" };

const $ = (id) => document.getElementById(id);

chrome.storage.sync.get(DEFAULTS).then((s) => {
  $("api").value = s.apiBase || DEFAULTS.apiBase;
  $("web").value = s.webOrigin || DEFAULTS.webOrigin;
});

$("save").addEventListener("click", async () => {
  await chrome.storage.sync.set({ apiBase: $("api").value.trim(), webOrigin: $("web").value.trim() });
  window.close();
});

$("go").addEventListener("click", async () => {
  const q = $("q").value.trim();
  if (!q) return;
  const { webOrigin } = { ...DEFAULTS, ...(await chrome.storage.sync.get(DEFAULTS)) };
  await chrome.tabs.create({ url: `${webOrigin}/search?q=${encodeURIComponent(q)}&mode=text` });
  window.close();
});

$("q").addEventListener("keydown", (e) => {
  if (e.key === "Enter") $("go").click();
});
