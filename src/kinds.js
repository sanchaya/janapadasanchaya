import { squish } from './text.js';

/**
 * Adds the kinds of song in data-sources/kinds.json as vachanakaaras: the Kannada name, the English name as
 * ankitha_naama, the group as time_period and the description as information. A kind already there keeps what it
 * has and only gets what it lacks, so running it again changes nothing.
 */
export async function addKinds(db, { groups }) {
  const have = new Map((await db.all('SELECT * FROM vachanakaaras')).map((p) => [squish(p.name), p]));
  let id = await db.value('SELECT COALESCE(MAX(id), 0) + 1 FROM vachanakaaras');
  const done = { added: 0, filled: 0 };
  for (const g of groups) {
    for (const k of g.kinds) {
      const row = { name: k.name[0], ankitha_naama: k.name[1], time_period: g.name[0], information: k.about[0] };
      const old = have.get(squish(row.name));
      if (!old) {
        await db.insert('vachanakaaras', { id: id++, ...row });
        done.added++;
        continue;
      }
      const missing = Object.fromEntries(Object.entries(row).filter(([key]) => !String(old[key] ?? '').trim()));
      if (!Object.keys(missing).length) continue;
      await db.update('vachanakaaras', old.id, missing);
      done.filled++;
    }
  }
  // Tell running copies of the site that the list changed, as add-vachanas does.
  if (done.added || done.filled) {
    for (const name of ['content', 'texts']) if (await db.value('SELECT value FROM meta WHERE name = ?', name) === undefined) await db.run('INSERT INTO meta (name, value) VALUES (?, 1)', name);
    await db.run("UPDATE meta SET value = value + 1 WHERE name IN ('content', 'texts')");
  }
  return done;
}
