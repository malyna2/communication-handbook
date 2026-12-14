const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { boot } = require('./reader-harness.cjs');
const root = path.join(__dirname, '../..');
const context = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(root, 'site', 'content.js'), 'utf8'), context);
const book = context.window.BOOK;

test('every page has a unique Latin slug and Ukrainian prose', () => {
  assert.ok(book.length > 0);
  assert.equal(new Set(book.map(c => c.slug)).size, book.length);
  book.forEach(c => {
    assert.match(c.slug, /^[a-z0-9-]+$/, c.id);
    assert.match(c.md, /[А-Яа-яІіЇїЄєҐґ]/, c.id);
  });
});

test('every module follows the module format', () => {
  const required = ['Навіщо це потрібно', 'Теорія', 'Типові помилки', 'Вправи', 'Критерій виконання', 'Джерела'];
  book.filter(c => c.id.startsWith('modules/')).forEach(c => {
    const h2 = Array.from(c.md.matchAll(/^## (.+)$/gm), m => m[1].trim());
    required.forEach(name => assert.ok(h2.some(h => h.startsWith(name)), `${c.id}: no "## ${name}"`));
  });
});

test('every page renders and its headings get ASCII ids', () => {
  const app = boot({ book });
  book.forEach(c => {
    app.navigate(c.slug);
    const ids = Array.from(app.elements.content.innerHTML.matchAll(/<h[1-6] id="([^"]+)"/g), m => m[1]);
    ids.forEach(id => assert.match(id, /^[a-z0-9_-]+$/, `${c.id}: ${id}`));
  });
});

test('the site loads only local files', () => {
  const html = fs.readFileSync(path.join(root, 'site/index.html'), 'utf8');
  const app = fs.readFileSync(path.join(root, 'site/app.js'), 'utf8');
  assert.match(html, /src="content.js"/);
  assert.doesNotMatch(html, /src="https?:/);
  // The one network call the reader may make is the optional progress sync (Supabase RPC).
  const fetches = app.match(/\bfetch\s*\([^\n]*/g) || [];
  assert.equal(fetches.length, 1);
  assert.match(app, /fetch\(String\(SYNC\.url\)[^\n]*\/rest\/v1\/rpc\//);
});
