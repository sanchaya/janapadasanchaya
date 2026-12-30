import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { addVachanas } from '../src/add-vachanas.js';
import { eventually, start } from './helper.js';

let s;
before(async () => {
  s = await start();
  await s.db.insert('reference_books', { id: 9, book_name: 'ಸಂಕೀರ್ಣ ವಚನ ಸಂಪುಟ ೪', book_volume: 'ಸಂಪುಟ ೯', publisher: 'ಪ್ರಾಧಿಕಾರ' });
  await s.db.insert('vachanakaaras', { id: 3, name: 'ನಂಜುಂಡಶಿವ\n', reference_book_id: 9 });
  await s.db.insert('vachanas', { id: 6, vachanaid: 1270, vachana: '', vachanakaara_id: 3 });
});
after(() => s.stop());
const at = { book: 'ಸಂಪುಟ ೯', page: '441', url: 'https://archive.org/details/x/page/n487' };
const file = {
  people: [{ name: 'ಹೊಸಬ', ankitha_naama: 'ಹೊಸಲಿಂಗ', book: 'ಸಂಪುಟ ೯' }],
  vachanas: [
    { ...at, number: 1269, poet: 'ನಂಜುಂಡಶಿವ', text: 'ಹೊಸಮಾತು ಕಂಡೆನಯ್ಯಾ\nನಂಜುಂಡಶಿವಾ.' },
    { ...at, number: 1270, poet: 'ನಂಜುಂಡಶಿವ', text: 'ಖಾಲಿ ಇದ್ದುದು ತುಂಬಿತ್ತು' },
    { ...at, number: 5, poet: 'ಹೊಸಬ', text: 'ಮೊದಲ ವಚನ' },
    { ...at, number: 1271, poet: 'ನಂಜುಂಡಶಿವ', move: 4, from: 'ಅಲ್ಲಮಪ್ರಭು' },
  ],
};

test('a file with a mistake changes nothing', async () => {
  for (const bad of [{ poet: 'ಯಾರೋ' }, { book: 'ಇಲ್ಲ' }, { page: '' }, { text: ' ' }, { url: 'javascript:1' }]) await assert.rejects(addVachanas(s.db, { ...file, vachanas: [file.vachanas[0], { ...file.vachanas[1], ...bad }] }));
  assert.equal(await s.db.value('SELECT COUNT(*) FROM vachanas'), 6);
  assert.equal(await s.db.value('SELECT COUNT(*) FROM vachanakaaras'), 3);
});
test('vachanas are added, filled in and moved once, and cite their book', async () => {
  assert.deepEqual(await addVachanas(s.db, file), { added: 3, moved: 1, skipped: 0 });
  assert.deepEqual(await addVachanas(s.db, file), { added: 0, moved: 0, skipped: 4 });
  assert.deepEqual((await s.db.all('SELECT vachanakaara_id AS p, vachanaid AS n FROM vachanas WHERE source_book_id = 9 ORDER BY id')).map((r) => ({ ...r })), [{ p: 3, n: 1271 }, { p: 3, n: 1270 }, { p: 3, n: 1269 }, { p: 4, n: 5 }]);
  const id = await s.db.value('SELECT id FROM vachanas WHERE vachanaid = 1269');
  const { headers } = await s.ask(`/vachanas/${id}`);
  const page = (await s.ask(headers.location)).body;
  assert.match(page, /<a [^>]*href="https:\/\/archive.org\/details\/x\/page\/n487">ಸಂಕೀರ್ಣ ವಚನ ಸಂಪುಟ ೪, ಸಂಪುಟ ೯, ವಚನ ೧೨೬೯, ಪುಟ ೪೪೧<\/a>/);
  assert.match(page, /ಪರಿಶೀಲನೆ ಬಾಕಿ/);
  const cite = (await s.ask(`${headers.location}/cite`)).body;
  assert.equal(cite.match(/ಪುಟ ೪೪೧/g).length, 5);
  assert.ok(await eventually(async () => (await s.ask('/vachanas?vachana=ಹೊಸಮಾತು')).body.includes('ನಂಜುಂಡಶಿವಾ')));
});
test('a vachana with a wrong number gives the number up to the one that belongs there', async () => {
  const from = 'ನಂಜುಂಡಶಿವ';
  const move = await s.db.value('SELECT id FROM vachanas WHERE vachanaid = 1270');
  assert.deepEqual(await addVachanas(s.db, { vachanas: [{ ...at, number: 1370, poet: from, move, from }, { ...at, number: 1270, poet: from, text: 'ನಿಜವಾದ ವಚನ' }] }), { added: 1, moved: 1, skipped: 0 });
  assert.equal(await s.db.value('SELECT vachanaid FROM vachanas WHERE id = ?', move), 1370);
});
test('texts that were not added from a book say nothing about one', async () => {
  const page = (await s.ask((await s.ask('/vachanas/1')).headers.location)).body;
  assert.doesNotMatch(page, /ಆಕರ:|ಪರಿಶೀಲನೆ ಬಾಕಿ|undefined|\[object/);
});
test('a song from Kannada Wikisource needs no page and shows its licence', async () => {
  const url = 'https://kn.wikisource.org/wiki/%E0%B2%9C%E0%B3%8B%E0%B2%97%E0%B3%81%E0%B2%B3';
  const books = [{ book_name: 'ಕನ್ನಡ ವಿಕಿಸೋರ್ಸ್', book_volume: '“ಜೋಗುಳ”', publisher: 'ಕನ್ನಡ ವಿಕಿಸೋರ್ಸ್, CC BY-SA 3.0' }];
  const song = { book: '“ಜೋಗುಳ”', number: 1, url, poet: 'ಹೊಸಬ', text: 'ಜೋ ಜೋ ಕಂದ\nಜೋ ಜೋ' };
  await assert.rejects(addVachanas(s.db, { books, vachanas: [{ ...song, url: 'https://kn.wikipedia.org/wiki/x' }] }));
  assert.deepEqual(await addVachanas(s.db, { books, vachanas: [song] }), { added: 1, moved: 0, skipped: 0 });
  const id = await s.db.value("SELECT id FROM vachanas WHERE vachana LIKE 'ಜೋ ಜೋ%'");
  const page = (await s.ask((await s.ask(`/vachanas/${id}`)).headers.location)).body;
  assert.match(page, new RegExp(`<a [^>]*href="${url}">ಕನ್ನಡ ವಿಕಿಸೋರ್ಸ್, “ಜೋಗುಳ”, [^<]+</a></span>, <a [^>]*href="https://creativecommons.org/licenses/by-sa/3.0/" rel="license">CC BY-SA 3.0</a>`));
  assert.doesNotMatch(page, /ಪುಟ (null|undefined)|ಭಾಷೆ:/);
});
test('a song in a dialect says which', async () => {
  const song = { book: '“ಜೋಗುಳ”', number: 2, url: 'https://kn.wikisource.org/wiki/x', poet: 'ಹೊಸಬ', text: 'ಪುತ್ತರಿ ನಮ್ಮೆ\nಪೊಯಿಲೇ ಪೊಯಿಲೇ', language: 'ಕೊಡವ' };
  assert.deepEqual(await addVachanas(s.db, { vachanas: [song] }), { added: 1, moved: 0, skipped: 0 });
  const id = await s.db.value("SELECT id FROM vachanas WHERE vachana LIKE 'ಪುತ್ತರಿ%'");
  assert.match((await s.ask((await s.ask(`/vachanas/${id}`)).headers.location)).body, /ಭಾಷೆ: ಕೊಡವ\./);
});
test('a song quoted in a journal article shows its page and the article\'s licence', async () => {
  const books = [{ book_name: 'AKSHARASURYA JOURNAL', book_volume: 'ಜಾನಪದ ಗೀತೆಗಳ ವೈವಿಧ್ಯತೆ', author: 'ಸೋಮಶೇಖರಪ್ಪ ಹೆಚ್.', publisher: 'AKSHARASURYA JOURNAL, CC BY 4.0', published_year: '2025' }];
  const song = { book: 'ಜಾನಪದ ಗೀತೆಗಳ ವೈವಿಧ್ಯತೆ', number: 1, page: 214, url: 'https://zenodo.org/records/17255141', poet: 'ಹೊಸಬ', text: 'ಏಳುತ್ತಾಲೇ ಎದ್ದು\nಯಾರ್ಯಾರ ನೆನೆಯಾಲೆ' };
  assert.deepEqual(await addVachanas(s.db, { books, vachanas: [song] }), { added: 1, moved: 0, skipped: 0 });
  const id = await s.db.value("SELECT id FROM vachanas WHERE vachana LIKE 'ಏಳುತ್ತಾಲೇ%'");
  assert.match((await s.ask((await s.ask(`/vachanas/${id}`)).headers.location)).body, /ಪುಟ ೨೧೪<\/a><\/span>, <a [^>]*href="https:\/\/creativecommons.org\/licenses\/by\/4.0\/" rel="license">CC BY 4.0<\/a>/);
});
