import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { start } from './helper.js';

let s;
before(async () => { s = await start({ site: 'janapada' }); });
after(() => s.stop());

test('the bar and the browser tab carry both spellings, and a page explains them', async () => {
  const home = (await s.ask('/')).body;
  assert.match(home, /<title>ಜನಪದ \| ಜಾನಪದ ಸಂಚಯ/);
  assert.match(home, /href="\/janapada-jaanapada"/);
  assert.match(home, /<h1><span class="flip"><span>ಜನಪದ<\/span><span>ಜಾನಪದ<\/span><\/span> ಸಂಚಯ </);
  assert.match(home, /<p class="lead">ಜನರ ಬಾಯಿಂದ/);
  const page = await s.ask('/janapada-jaanapada');
  assert.equal(page.statusCode, 200);
  assert.match(page.body, /<title>ಜನಪದ ಮತ್ತು ಜಾನಪದ \| ಜನಪದ \| ಜಾನಪದ ಸಂಚಯ<\/title>/);
  assert.match((await s.ask('/en/janapada-jaanapada')).body, /<h1>Janapada and jaanapada/);
});
