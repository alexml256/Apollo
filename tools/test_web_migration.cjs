const assert = require("node:assert/strict");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {browserType} = require("./test_offline.cjs");

// The earlier release stored its library and settings under other names.
// Those names are seeded here only, to check that the first launch adopts them.
const input = process.argv[2];
const url = pathToFileURL(path.resolve(input)).href;
const launchOptions = {headless:true,executablePath:process.env.APOLLO_TEST_BROWSER || undefined};
const status = (page,text) => page.locator("#status").filter({hasText:text}).waitFor();
const card = (page,name) => page.getByRole("button",{name,exact:true});
const titles = page => page.evaluate(() => library.map(item => item.title).sort());
// Opening a missing database starts an upgrade; aborting it leaves nothing behind.
const legacyDatabaseExists = page => page.evaluate(() => new Promise(resolve => {
  const opened = indexedDB.open("GlyphWorkspace");
  opened.onupgradeneeded = () => { opened.transaction.abort(); resolve(false); };
  opened.onsuccess = () => { opened.result.close(); resolve(true); };
  opened.onerror = () => resolve(false);
}));

async function seed(context) {
  const page = await context.newPage();
  await page.goto(url);
  await status(page,"Local library");
  await page.evaluate(async () => {
    const model = async text => JSON.parse(DocModel.decode.decode(await apolloCodec(5,DocModel.utf8.encode(text))));
    // Models are prepared first. A transaction ends when control returns to the event loop.
    const [replaced,stored,kept,linked,retired,first] = await Promise.all([
      "Replaced by a newer revision.","Stored by the earlier release.","Saved by Apollo.",
      "A draft that points to its previous revision.",
      "A revision written while another tab retired the document.","A draft from the first release."
    ].map(model));
    const write = (db,records) => new Promise((resolve,reject) => {
      const tx = db.transaction(["library","contents"],"readwrite");
      for (const [meta,content] of records) {
        tx.objectStore("library").put(meta);
        tx.objectStore("contents").put(content,meta.id);
      }
      tx.oncomplete = resolve;
      tx.onabort = () => reject(tx.error);
    });
    const meta = (id,title,source) => ({id,title,source,type:"document",time:1700000000000,revision:1,starred:false});
    const opened = indexedDB.open("GlyphWorkspace",1);
    await new Promise((resolve,reject) => {
      opened.onupgradeneeded = () => {
        opened.result.createObjectStore("library",{keyPath:"id"});
        opened.result.createObjectStore("contents");
      };
      opened.onsuccess = resolve;
      opened.onerror = () => reject(opened.error);
    });
    await write(opened.result,[
      [meta("db-1","Replaced database draft","glyph"),replaced],
      [meta("db-2","Legacy database draft","txt"),stored]
    ]);
    opened.result.close();
    // A document saved by this release wins over the earlier copy of the same ID.
    await write(database,[[meta("db-1","Kept by Apollo","apollo"),kept]]);
    const revision = "4b6f5f2e-3e2c-4f83-9a71-92a5e2a6f101";
    const superseded = "glyph.recovery.v2."+revision+".11111111-1111-4111-8111-111111111111";
    localStorage.setItem("glyph.recovery.v2."+revision+"."+DocModel.uuid(),JSON.stringify({
      meta:{...meta(revision,"Linked draft","glyph"),revision:2},content:linked,parent:superseded
    }));
    const retiredId = "d6a9b3b0-6a27-4c64-9f19-2f1a6f1fd201";
    localStorage.setItem("glyph.recovery.v2."+retiredId+"."+DocModel.uuid(),JSON.stringify({
      meta:meta(retiredId,"Retired draft","glyph"),content:retired
    }));
    localStorage.setItem("glyph.recovery.metadata.v2."+retiredId+".deleted","glyph.recovery.v2."+retiredId+".22222222-2222-4222-8222-222222222222");
    localStorage.setItem("glyph.recovery.v1.9d2c4ab4-2a4e-4d70-9a04-5ee2f2f7c502",JSON.stringify({
      meta:meta("9d2c4ab4-2a4e-4d70-9a04-5ee2f2f7c502","First release draft","txt"),content:first
    }));
    localStorage.setItem("glyph.theme","sepia");
    localStorage.setItem("apollo.theme","dark");
    localStorage.setItem("glyph.libraryList","1");
    localStorage.setItem("glyph.snippets",JSON.stringify([{name:"Signature",text:"Apollo"}]));
  });
  await page.close();
}

async function adopted(page) {
  assert.deepEqual(await titles(page),[
    "First release draft","Kept by Apollo","Legacy database draft","Linked draft","Retired draft (recovery copy)"
  ]);
  assert.equal(await page.locator("#theme").inputValue(),"dark","A setting saved by Apollo is kept");
  assert.ok(await page.locator("#cards").evaluate(node => node.classList.contains("list")),"The list view carries over");
  assert.deepEqual(await page.evaluate(() => snippets),[{name:"Signature",text:"Apollo"}]);
  const labels = await page.locator(".file-type").allTextContents();
  assert.ok(labels.includes("APOLLO") && !labels.some(label => label==="GLYPH"),"Cards show the new format name");
  const storage = await page.evaluate(async () => {
    const names = Array.from({length:localStorage.length},(_,index) => localStorage.key(index));
    const linked = readRecoveryEntry("4b6f5f2e-3e2c-4f83-9a71-92a5e2a6f101");
    return {
      previous: names.filter(name => name.startsWith("glyph.")),
      parent: linked?.key && localStorage.getItem(linked.key) && JSON.parse(localStorage.getItem(linked.key)).parent,
      source: linked?.meta.source,
      marker: localStorage.getItem("apollo.recovery.metadata.v2.d6a9b3b0-6a27-4c64-9f19-2f1a6f1fd201.deleted")
    };
  });
  assert.deepEqual(storage.previous,[],"The previous keys are gone");
  assert.match(storage.parent,/^apollo\.recovery\.v2\.4b6f5f2e/u,"A revision link follows its key");
  assert.equal(storage.source,"apollo");
  assert.match(storage.marker,/^apollo\.recovery\.v2\.d6a9b3b0/u,"A retirement marker follows its key");
  assert.equal(await legacyDatabaseExists(page),false,"The previous database is removed after the copy");
  await card(page,"Legacy database draft").click();
  await page.locator("#sheet").getByText("Stored by the earlier release.").waitFor();
  await page.locator("#home").click(); await status(page,"Local library");
  await card(page,"Kept by Apollo").click();
  await page.locator("#sheet").getByText("Saved by Apollo.").waitFor();
  await page.locator("#home").click(); await status(page,"Local library");
  await card(page,"First release draft").click();
  await page.locator("#sheet").getByText("A draft from the first release.").waitFor();
}

async function run() {
  const browser = await browserType.launch(launchOptions);
  try {
    // Where the earlier release never ran, nothing is created or changed.
    const fresh = await browser.newContext({offline:true});
    try {
      const page = await fresh.newPage();
      await page.goto(url);
      await status(page,"Local library");
      assert.equal(await legacyDatabaseExists(page),false,"Nothing is created for the earlier release");
      assert.deepEqual(await page.evaluate(() => Array.from({length:localStorage.length},(_,index) => localStorage.key(index))
        .filter(name => !name.startsWith("apollo."))),[]);
    } finally { await fresh.close(); }

    const context = await browser.newContext({offline:true});
    try {
      await seed(context);
      const page = await context.newPage();
      await page.goto(url);
      await status(page,"Local library");
      await adopted(page);
      // A later launch finds nothing left to adopt and changes nothing.
      await page.reload();
      await status(page,"Local library");
      await adopted(page);
    } finally { await context.close(); }
  } finally { await browser.close(); }
  console.log("The first launch adopted the earlier library, settings, drafts, and retirement markers, and left nothing behind.");
}

run().catch(error => {console.error(error);process.exitCode=1;});
