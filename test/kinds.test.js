import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { after, before, test } from 'node:test';
import { addKinds } from '../src/kinds.js';
import { eventually, start } from './helper.js';

const kinds = JSON.parse(readFileSync(new URL('../data-sources/kinds.json', import.meta.url), 'utf8'));
const all = kinds.groups.flatMap((g) => g.kinds);
let s;
before(async () => {
  s = await start({ site: 'janapada' });
  await s.db.insert('vachanakaaras', { id: 3, name: 'ಬೀಸುವ ಪದ', information: 'ಬೀಸುವಾಗ ಹೆಂಗಸರು ಹಾಡುವ ಪದಗಳು.' });
});
after(() => s.stop());

test('the list of kinds is whole: every kind has two names, a description and a known source, once', () => {
  assert.equal(new Set(all.map((k) => k.name[0])).size, all.length);
  for (const k of all) {
    assert.ok(k.name.every(Boolean) && k.about.every(Boolean), k.name[0]);
    assert.ok(k.sources.length && k.sources.every((x) => kinds.sources[x]), k.name[0]);
  }
});

test('kinds are added once, an old kind keeps its words, and /kinds shows them in their groups', async () => {
  assert.deepEqual(await addKinds(s.db, kinds), { added: all.length - 1, filled: 1 });
  assert.deepEqual(await addKinds(s.db, kinds), { added: 0, filled: 0 });
  const old = await s.db.get('SELECT * FROM vachanakaaras WHERE id = 3');
  assert.equal(old.information, 'ಬೀಸುವಾಗ ಹೆಂಗಸರು ಹಾಡುವ ಪದಗಳು.');
  assert.equal(old.ankitha_naama, 'Grinding songs');
  assert.equal(old.time_period, 'ದುಡಿಮೆಯ ಹಾಡುಗಳು');
  assert.ok(await eventually(async () => (await s.ask('/kinds')).body.includes('ಜೋಗುಳ')));
  const { body } = await s.ask('/kinds');
  const order = kinds.groups.map((g) => body.indexOf(`>${g.name[0]}<`));
  assert.ok(order.every((i, n) => i > 0 && (n === 0 || i > order[n - 1])), String(order));
  assert.match((await s.ask('/kinds?q=lullab')).body, /ಜೋಗುಳ/);
});

test('a kind with no songs yet has a page that says so', async () => {
  const id = await s.db.value("SELECT id FROM vachanakaaras WHERE name = 'ಜೋಗುಳ'");
  let res = await s.ask(`/kinds/${id}`);
  if (res.statusCode === 301) res = await s.ask(res.headers.location);
  assert.equal(res.statusCode, 200);
  assert.match(res.body, /ಲಾಲಿ ಪದಗಳು/);
  assert.match(res.body, /ಇಂಗ್ಲಿಷ್ ಹೆಸರು/);
  assert.match(res.body, /ಮನೆ ಮತ್ತು ಸಂಸ್ಕಾರದ ಹಾಡುಗಳು/);
});
