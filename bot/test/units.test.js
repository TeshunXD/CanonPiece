import { test } from 'node:test';
import assert from 'node:assert/strict';
process.env.DB_PATH = ':memory:';
const { cost, progress } = await import('../src/levels.js');
const { duration, words } = await import('../src/util.js');
const { broken, Window } = await import('../src/features/automod.js');
const { defaults } = await import('../src/db.js');
const { questions } = await import('../src/features/trivia.js');

test('levels', () => {
  assert.deepEqual(progress(0), { level: 0, into: 0, needed: 100 });
  assert.equal(progress(99).level, 0);
  assert.deepEqual(progress(100), { level: 1, into: 0, needed: cost(1) });
});

test('durations', () => {
  assert.equal(duration('1d12h'), 36 * 36e5);
  assert.equal(words(90 * 60_000), '1 hour 30 minutes');
  for (const bad of ['', '5', 'soon', '1y', '-5m', '1s', '999w']) assert.throws(() => duration(bad), bad);
});

test('automod rules', () => {
  const all = { automod: { ...defaults.automod, caps: true, links: true }, bannedWords: ['ass', 'c++'] };
  assert.equal(broken({ content: 'A classic assassin' }, all), null);
  assert.equal(broken({ content: 'You ASS!' }, all), 'a banned word');
  assert.equal(broken({ content: 'c++ time' }, all), 'a banned word');
  assert.equal(broken({ content: 'https://discord.com/invite/abc' }, all), 'a Discord invite');
  assert.equal(broken({ content: 'see https://example.com' }, all), 'a link');
  assert.equal(broken({ content: 'see https://example.com' }, defaults), null);
  assert.equal(broken({ content: 'STOP SHOUTING AT ME PLEASE' }, all), 'mostly capital letters');
  assert.equal(broken({ content: 'hi', mentions: 6 }, all), 'too many mentions');
});

test('sliding window forgets old events', () => {
  const window = new Window(1000);
  window.hit('a', 0); window.hit('a', 500);
  assert.equal(window.hit('a', 1200), 2);
});

test('trivia questions fit on buttons', () => {
  for (const [question, ...answers] of questions) {
    assert.equal(new Set(answers).size, 4, question);
    assert.ok(answers.every((text) => text.length <= 80));
  }
});
