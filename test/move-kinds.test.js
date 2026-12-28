import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { kindMoves, moveKinds, UNSORTED } from '../src/move-kinds.js';
import { start } from './helper.js';

let s;
before(async () => {
  s = await start({ site: 'janapada' });
  await s.db.insert('reference_books', { id: 7, book_volume: 'ಹಳ್ಳಿಯ ಹಾಡು' });
  await s.db.insert('vachanakaaras', { id: 5, name: UNSORTED, reference_book_id: 7 });
  await s.db.insert('vachanakaaras', { id: 6, name: 'ಜೋಗುಳ' });
  for (const [id, n, text] of [[20, 1, 'ಜೋ ಜೋ ಕಂದ'], [21, 2, 'ಬೀಸುವ ಕಲ್ಲು'], [22, 3, 'ಇನ್ನೊಂದು']]) await s.db.insert('vachanas', { id, vachanaid: n, vachana: text, vachanakaara_id: 5, source_book_id: 7 });
});
after(() => s.stop());

test('a waiting song moves to the kind its file gives, keeping its id, and only when its words match', async () => {
  const file = { vachanas: [
    { book: 'ಹಳ್ಳಿಯ ಹಾಡು', number: 1, poet: 'ಜೋಗುಳ', text: 'ಜೋ ಜೋ ಕಂದ\n' },
    { book: 'ಹಳ್ಳಿಯ ಹಾಡು', number: 2, poet: 'ಜೋಗುಳ', text: 'ಬೇರೆ ಹಾಡು' }, // renumbered: another song now has number 2
    { book: 'ಹಳ್ಳಿಯ ಹಾಡು', number: 3, poet: UNSORTED, text: 'ಇನ್ನೊಂದು' },
  ] };
  const moves = await kindMoves(s.db, [file]);
  assert.deepEqual(moves, [[20, 6]]);
  await moveKinds(s.db, moves);
  assert.equal(await s.db.value('SELECT vachanakaara_id FROM vachanas WHERE id = 20'), 6);
  assert.equal(await s.db.value('SELECT COUNT(*) FROM vachanas WHERE vachanakaara_id = 5'), 2);
  assert.deepEqual(await kindMoves(s.db, [file]), []);
});
