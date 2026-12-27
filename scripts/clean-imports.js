// Once for each NAME: copies the database to data/before-NAME.sqlite3, then takes out the unreviewed imported songs that
// the files in data-sources/songs/ no longer have (src/clean-imports.js says which are kept).
//   node scripts/clean-imports.js NAME data/janapada.sqlite3
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { cleanImports } from '../src/clean-imports.js';
import { openDb } from '../src/db.js';

const [name, address] = process.argv.slice(2);
if (!/^[\w-]+$/.test(name ?? '') || !address) throw new Error('Usage: node scripts/clean-imports.js NAME DATABASE');
const backup = join(dirname(address), `before-${name}.sqlite3`);
if (existsSync(backup)) process.exit(0); // done before
const db = await openDb(address);
try {
  const count = () => db.value('SELECT COUNT(*) FROM vachanas');
  const before = await count();
  await db.run(`VACUUM INTO '${backup}'`);
  const files = readdirSync('data-sources/songs').filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(join('data-sources/songs', f), 'utf8')));
  const { removed, kept } = await cleanImports(db, files);
  console.log(`Copied the database to ${backup}. Songs: ${before} before, ${await count()} after; ${removed} removed, ${kept} kept because someone has worked on them.`);
} finally { await db.close(); }
