import { squish } from './text.js';

export const UNSORTED = 'ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು';

/**
 * The songs that wait under ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು on the site and that their file now gives another kind, as
 * [id, kind id] pairs. A song is matched by its book, number and words, so one that an import renumbered is never moved
 * onto another song's row, and one the kind already has is left alone.
 */
export async function kindMoves(db, files) {
  const kinds = new Map((await db.all('SELECT id, name FROM vachanakaaras')).map((p) => [squish(p.name), p.id]));
  const unsorted = kinds.get(squish(UNSORTED));
  if (!unsorted) return [];
  const books = new Map((await db.all('SELECT id, book_volume FROM reference_books')).map((b) => [squish(b.book_volume ?? ''), b.id]));
  const rows = await db.all(`SELECT v.id, v.vachanaid, v.vachanakaara_id AS kind, COALESCE(v.source_book_id, p.reference_book_id) AS book, v.vachana
    FROM vachanas v JOIN vachanakaaras p ON p.id = v.vachanakaara_id`);
  const at = (kind, book, n) => `${kind} ${book} ${n}`;
  const waiting = new Map(rows.filter((r) => r.kind === unsorted).map((r) => [at(r.kind, r.book, r.vachanaid), r]));
  const have = new Set(rows.map((r) => at(r.kind, r.book, r.vachanaid)));
  const moves = [];
  for (const { vachanas = [] } of files) {
    for (const v of vachanas) {
      const kind = kinds.get(squish(v.poet ?? ''));
      const book = books.get(squish(v.book ?? ''));
      if (!kind || kind === unsorted || !book || !v.text || have.has(at(kind, book, v.number))) continue;
      const r = waiting.get(at(unsorted, book, v.number));
      if (r?.vachana !== v.text.trim().normalize('NFC')) continue;
      moves.push([r.id, kind]);
      waiting.delete(at(unsorted, book, v.number));
      have.add(at(kind, book, v.number));
    }
  }
  return moves;
}

/** Files each song of the list under its kind, and tells running copies of the site. */
export async function moveKinds(db, moves) {
  if (!moves.length) return;
  await db.batch([["UPDATE meta SET value = value + 1 WHERE name IN ('content', 'texts')"], ...moves.map(([id, kind]) => db.updating('vachanas', id, { vachanakaara_id: kind }))]);
}
