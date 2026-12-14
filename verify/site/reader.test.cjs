const test = require('node:test');
const assert = require('node:assert/strict');

const book = [
  { id: 'modules/01-a', slug: 'modul-1-pryklad', title: 'Модуль 1: Приклад', nav: 'Приклад',
    num: '1', part: 'Основа', md: '# Модуль 1: Приклад\n\n## Навіщо це потрібно\n\nУкраїнський текст.\n\n```text\nшаблон\n```' },
  { id: 'pages/99-whats-new', slug: 'shcho-novoho', title: 'Що нового', nav: 'Що нового', num: '', part: 'Що нового',
    md: '# Що нового\n\n## Випуск — 14 грудня 2026\n\nНовий текст: [Приклад](#modul-1-pryklad).' }
];

const { boot: bootReader } = require('./reader-harness.cjs');
function boot(options={}) { return bootReader({ ...options, book }); }

test('the reader opens in Ukrainian with Latin heading ids', () => {
  const app = boot();
  assert.equal(app.document.documentElement.lang, 'uk');
  assert.match(app.elements.content.innerHTML, /Український текст/);
  assert.match(app.elements.content.innerHTML, /id="navishcho-tse-potribno"/);
  assert.match(app.elements.content.innerHTML, /Копіювати/);
  assert.match(app.elements.nav.innerHTML, /Приклад/);
  assert.equal(app.elements.search.placeholder, 'Шукати в модулях…');
  assert.match(app.elements.wnBody.innerHTML, /Новий текст/);
});

test('search finds Ukrainian text and says when nothing matches', () => {
  const app = boot();
  app.elements.search.value = 'Український';
  app.elements.search.listeners.input.call(app.elements.search);
  assert.match(app.elements.searchResults.innerHTML, /Приклад/);
  app.elements.search.value = 'zzzz';
  app.elements.search.listeners.input.call(app.elements.search);
  assert.match(app.elements.searchResults.innerHTML, /Нічого не знайдено/);
});

test('progress survives navigation and the What\'s New popup is marked seen', () => {
  const app = boot({ storage: { 'pos:modul-1-pryklad': '{"p":70,"d":0,"i":0}' } });
  app.navigate('shcho-novoho');
  app.navigate('modul-1-pryklad');
  assert.equal(JSON.parse(app.storage['pos:modul-1-pryklad']).p, 70);
  assert.ok(app.storage.wn_seen);
});

test('legacy links work even when localStorage is unavailable', () => {
  const app = boot({ hash: '#/legacy', blockedStorage: true });
  assert.match(app.elements.content.innerHTML, /Український текст/);
});

test('reading settings are applied, shown and remembered', () => {
  const app = boot();
  const root = app.document.documentElement;
  assert.equal(app.elements.readerBtn.title, 'Налаштування читання');
  assert.equal(app.elements['theme-paper'].textContent, 'Папір');
  assert.equal(app.elements['font-serif'].textContent, 'Із засічками');
  assert.equal(root.getAttribute('data-theme'), 'auto');
  app.elements['theme-paper'].listeners.click();
  app.elements['font-serif'].listeners.click();
  app.elements.sizeUp.listeners.click();
  assert.equal(root.getAttribute('data-theme'), 'paper');
  assert.equal(root.getAttribute('data-font'), 'serif');
  assert.equal(root.style['--fs-scale'], '1.1');
  assert.equal(app.elements.sizeValue.textContent, '110%');
  assert.equal(app.elements['theme-paper'].getAttribute('aria-pressed'), 'true');
  assert.equal(app.elements['theme-auto'].getAttribute('aria-pressed'), 'false');
  const again = boot({ storage: app.storage }).document.documentElement;
  assert.equal(again.getAttribute('data-theme'), 'paper');
  assert.equal(again.getAttribute('data-font'), 'serif');
  assert.equal(again.style['--fs-scale'], '1.1');
});

test('text size stays within its steps and unknown stored settings fall back to the defaults', () => {
  const app = boot({ storage: { theme: 'neon', font: 'comic', text_size: '7' } });
  const root = app.document.documentElement;
  assert.equal(root.getAttribute('data-theme'), 'auto');
  assert.equal(root.getAttribute('data-font'), 'sans');
  assert.equal(root.style['--fs-scale'], '1');
  for (let i = 0; i < 12; i++) app.elements.sizeUp.listeners.click();
  assert.equal(app.elements.sizeValue.textContent, '160%');
  assert.equal(app.elements.sizeUp.disabled, true);
  for (let i = 0; i < 12; i++) app.elements.sizeDown.listeners.click();
  assert.equal(app.elements.sizeValue.textContent, '85%');
  assert.equal(app.elements.sizeDown.disabled, true);
  assert.equal(app.storage.text_size, '0.85');
});

test('reading settings still change the page when localStorage is unavailable', () => {
  const app = boot({ blockedStorage: true });
  app.elements['theme-dark'].listeners.click();
  app.elements.sizeDown.listeners.click();
  assert.equal(app.document.documentElement.getAttribute('data-theme'), 'dark');
  assert.equal(app.document.documentElement.style['--fs-scale'], '0.9');
});

test('an isolated pipe row renders as prose and does not freeze the reader', () => {
  const odd = structuredClone(book);
  odd[0].md += '\n\n| окремий рядок | без роздільника |\n';
  const app = bootReader({ book: odd });
  assert.match(app.elements.content.innerHTML, /окремий рядок/);
});
