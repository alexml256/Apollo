"use strict";

// The earlier release stored the library and its settings under other names.
// Those identifiers appear only here. Settings and recovery drafts move before
// any script reads its keys, and the library database is adopted when it opens.
(function adoptLegacySettings() {
  const previous = "glyph.", current = "apollo.", markers = previous + "recovery.metadata.";
  const keys = [];
  try {
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key?.startsWith(previous)) keys.push(key);
    }
  } catch { return; }
  // Retirement markers move first, so a draft keeps its state if storage fills up midway.
  keys.sort((a,b) => Number(b.endsWith(".deleted")) - Number(a.endsWith(".deleted")));
  for (const key of keys) {
    try {
      const value = localStorage.getItem(key);
      if (value===null) continue;
      const next = current + key.slice(previous.length);
      // A value saved by this release is newer than the earlier copy.
      if (localStorage.getItem(next)===null) localStorage.setItem(next,adopted(key,value));
      localStorage.removeItem(key);
    } catch { /* The previous entry waits for a later launch. */ }
  }
  function adopted(key,value) {
    if (key.startsWith(markers)) {
      // Flags and titles are JSON. A retirement marker holds a key name as plain text.
      return value.startsWith(previous) ? current + value.slice(previous.length) : value;
    }
    try {
      const item = JSON.parse(value);
      let changed = false;
      if (typeof item.parent==="string" && item.parent.startsWith(previous)) { item.parent = current + item.parent.slice(previous.length); changed = true; }
      if (item.meta?.source==="glyph") { item.meta.source = "apollo"; changed = true; }
      return changed ? JSON.stringify(item) : value;
    } catch { return value; }
  }
})();

// Copies the documents of the earlier release into the open library once.
// Documents saved by this release are kept, and the previous database is removed
// only after the copy commits.
async function adoptLegacyLibrary(database) {
  const previous = "GlyphWorkspace";
  if (!database) return;
  const settled = request => new Promise((resolve,reject) => { request.onsuccess = () => resolve(request.result); request.onerror = () => reject(request.error); });
  const opened = indexedDB.open(previous,1);
  // An upgrade means the earlier release never ran here. Aborting leaves nothing behind.
  opened.onupgradeneeded = () => opened.transaction.abort();
  let source;
  try { source = await settled(opened); } catch { return; }
  source.onversionchange = () => source.close();
  const names = Array.from(source.objectStoreNames);
  if (!names.includes("library") || !names.includes("contents")) { source.close(); return; }
  const reading = source.transaction(["library","contents"]);
  // The requests start together. A transaction ends when control returns to the event loop.
  const [metas,keys,contents] = await Promise.all(["library","contents","contents"].map((name,i) => {
    const store = reading.objectStore(name);
    return settled(i===1 ? store.getAllKeys() : store.getAll());
  }));
  source.close();
  const stored = new Set(await settled(database.transaction("library").objectStore("library").getAllKeys()));
  const values = new Map(keys.map((key,i) => [key,contents[i]]));
  await new Promise((resolve,reject) => {
    const tx = database.transaction(["library","contents"],"readwrite");
    for (const meta of metas) {
      if (stored.has(meta.id)) continue;
      tx.objectStore("library").put(meta.source==="glyph" ? {...meta,source:"apollo"} : meta);
      if (values.has(meta.id)) tx.objectStore("contents").put(values.get(meta.id),meta.id);
    }
    tx.oncomplete = () => resolve();
    tx.onabort = () => reject(tx.error);
  });
  await new Promise(resolve => {
    const request = indexedDB.deleteDatabase(previous);
    request.onsuccess = request.onerror = request.onblocked = () => resolve();
  });
}
