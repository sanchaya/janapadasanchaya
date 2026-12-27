import { squish } from './text.js';

const USED = ['annotations', 'suggestions', 'review_vachanas', 'old_vachanas', 'daily_vachanas'];

/**
 * Takes out the unreviewed songs that an import added and its file no longer has, so that a corrected file can replace them.
 * files: the song files, as add-vachanas.js reads them. Only rows of a file's own book and kind are looked at, and a row
 * that someone has reviewed, noted, suggested a change to or picked for a day is kept. Returns what was removed and kept.
 */
export async function cleanImports(db, files) {
  const done = { removed: 0, kept: 0 };
  const list = [];
  for (const { books = [], vachanas = [] } of files) {
    const want = new Set(vachanas.map((v) => `${squish(v.poet)} ${v.number} ${v.text.trim().normalize('NFC')}`));
    for (const b of books) {
      const rows = await db.all(`SELECT v.id, v.vachanaid, v.vachana, v.reviewed, p.name AS poet FROM vachanas v JOIN vachanakaaras p ON p.id = v.vachanakaara_id
        JOIN reference_books r ON r.id = v.source_book_id WHERE r.book_volume = ?`, b.book_volume);
      for (const r of rows) {
        if (!vachanas.some((v) => squish(v.poet) === squish(r.poet)) || want.has(`${squish(r.poet)} ${r.vachanaid} ${r.vachana}`)) continue;
        let used = r.reviewed;
        for (const t of USED) used ||= await db.value(`SELECT COUNT(*) FROM ${t} WHERE vachana_id = ?`, r.id);
        if (used) { done.kept++; continue; }
        list.push(['DELETE FROM vachanas WHERE id = ?', r.id]);
        done.removed++;
      }
    }
  }
  if (list.length) await db.batch([["UPDATE meta SET value = value + 1 WHERE name IN ('content', 'texts')"], ...list]);
  return done;
}
