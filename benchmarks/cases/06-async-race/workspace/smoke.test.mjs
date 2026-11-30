import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SearchState } from './search.mjs';

test('single request', async () => {
    const s = new SearchState(async q => [q]);
    assert.deepEqual(await s.search('hi'), ['hi']);
    assert.deepEqual(s.results, ['hi']);
    assert.equal(s.busy, false);
});
