// Files the songs that wait under ಬಗೆ ಗುರುತಿಸಬೇಕಿರುವ ಹಾಡು under the kind their file in data-sources/songs/ now gives.
// Before it moves any it copies the database to data/before-kinds-DATETIME.sqlite3.
//   node scripts/move-kinds.js data/janapada.sqlite3
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { openDb } from '../src/db.js';
import { kindMoves, moveKinds } from '../src/move-kinds.js';

const [address] = process.argv.slice(2);
if (!address) throw new Error('Usage: node scripts/move-kinds.js DATABASE');
const db = await openDb(address);
try {
  const files = readdirSync('data-sources/songs').filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(join('data-sources/songs', f), 'utf8')));
  const moves = await kindMoves(db, files);
  if (moves.length) {
    const backup = join(dirname(address), `before-kinds-${new Date().toISOString().slice(0, 16).replace(':', '')}.sqlite3`);
    if (!existsSync(backup)) await db.run(`VACUUM INTO '${backup}'`);
    await moveKinds(db, moves);
    console.log(`${moves.length} songs filed under their kind; the database was copied to ${backup} first.`);
  }
} finally { await db.close(); }
