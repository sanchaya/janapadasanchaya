// Adds the kinds of song in data-sources/kinds.json, or fills in what a kind lacks.
//   npm run add-kinds -- data/janapada.sqlite3
import { readFileSync } from 'node:fs';
import { addKinds } from '../src/kinds.js';
import { openDb } from '../src/db.js';

const [address] = process.argv.slice(2);
if (!address) throw new Error('Usage: npm run add-kinds -- DATABASE');
const db = await openDb(address);
try {
  const { added, filled } = await addKinds(db, JSON.parse(readFileSync(new URL('../data-sources/kinds.json', import.meta.url), 'utf8')));
  console.log(`${added} kinds of song added, ${filled} filled in.`);
} finally { await db.close(); }
