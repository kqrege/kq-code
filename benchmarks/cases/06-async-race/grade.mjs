import { test } from 'node:test';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const { SearchState } = await import(pathToFileURL(join(process.argv[2], 'search.mjs')));

function setup() {
    const pending = new Map();
    const state = new SearchState(q => new Promise((resolve, reject) => pending.set(q, {resolve, reject})));
    return {state, pending};
}

test('old success cannot end latest busy state', async () => {
    const {state: s, pending: p} = setup();
    const a = s.search('a');
    const b = s.search('b');
    p.get('a').resolve(['a']);
    assert.deepEqual(await a, ['a']);
    assert.equal(s.busy, true);
    assert.deepEqual(s.results, []);
    p.get('b').resolve(['b']);
    assert.deepEqual(await b, ['b']);
    assert.deepEqual(s.results, ['b']);
    assert.equal(s.busy, false);
});

test('stale failure cannot overwrite latest success', async () => {
    const {state: s, pending: p} = setup();
    const a = s.search('a');
    const b = s.search('b');
    p.get('b').resolve(['b']);
    await b;
    const err = new Error('old');
    p.get('a').reject(err);
    await assert.rejects(a, e => e === err);
    assert.equal(s.error, null);
    assert.deepEqual(s.results, ['b']);
    assert.equal(s.busy, false);
});

test('latest failure preserves prior results; stale success ignored', async () => {
    const {state: s, pending: p} = setup();
    const seed = s.search('seed');
    p.get('seed').resolve(['seed']);
    await seed;
    const a = s.search('a');
    const b = s.search('b');
    const err = new Error('latest');
    p.get('b').reject(err);
    await assert.rejects(b, e => e === err);
    p.get('a').resolve(['a']);
    await a;
    assert.equal(s.error, err);
    assert.deepEqual(s.results, ['seed']);
    assert.equal(s.busy, false);
    const c = s.search('c');
    p.get('c').resolve(['c']);
    await c;
    assert.equal(s.error, null);
});
