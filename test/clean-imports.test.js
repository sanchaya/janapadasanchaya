import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { addVachanas } from '../src/add-vachanas.js';
import { cleanImports } from '../src/clean-imports.js';
import { start } from './helper.js';

let s;
before(async () => { s = await start(); });
after(() => s.stop());
const at = { book: 'ಲಾವಣಿಗಳು', poet: 'ಲಾವಣಿ', page: '4', url: 'https://archive.org/details/x/page/n4' };
const file = (texts) => ({ books: [{ book_name: 'ಲಾವಣಿಗಳು', book_volume: 'ಲಾವಣಿಗಳು' }], people: [{ name: 'ಲಾವಣಿ', book: 'ಲಾವಣಿಗಳು' }],
  vachanas: texts.map((text, i) => ({ ...at, number: i + 1, text })) });

test('pieces that a file no longer has go, unless someone has worked on them', async () => {
  await addVachanas(s.db, file(['ಒಂದು ತುಂಡು', 'ಎರಡು ತುಂಡು', 'ಮೂರು ತುಂಡು', 'ಹೊರಗಿನ ಸಾಲು']));
  const third = await s.db.value("SELECT id FROM vachanas WHERE vachana = 'ಮೂರು ತುಂಡು'");
  await s.db.insert('annotations', { vachana_id: third, user_id: 1, start_at: 0, end_at: 4, quote: 'ಮೂರು', body: '' });
  const whole = file(['ಒಂದು ತುಂಡು', 'ಇಡೀ ಲಾವಣಿ\n\nಎರಡನೆ ನುಡಿ']);
  assert.deepEqual(await cleanImports(s.db, [whole]), { removed: 2, kept: 1 });
  await addVachanas(s.db, whole);
  const left = (await s.db.all("SELECT vachana FROM vachanas WHERE source_url LIKE '%/x/%' ORDER BY vachanaid")).map((r) => r.vachana);
  assert.deepEqual(left, ['ಒಂದು ತುಂಡು', 'ಇಡೀ ಲಾವಣಿ\n\nಎರಡನೆ ನುಡಿ', 'ಮೂರು ತುಂಡು']);
  assert.deepEqual(await cleanImports(s.db, [whole]), { removed: 0, kept: 1 });
});
