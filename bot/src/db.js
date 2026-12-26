// All saved state lives in one SQLite file. Calls are synchronous, so each function here is atomic.
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

const path = process.env.DB_PATH || 'data/bot.db';
if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true });
const sqlite = new DatabaseSync(path);

sqlite.exec(`
PRAGMA journal_mode = WAL;
CREATE TABLE IF NOT EXISTS settings (guild TEXT PRIMARY KEY, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS members (
  guild TEXT, user TEXT, xp INTEGER NOT NULL DEFAULT 0, berries INTEGER NOT NULL DEFAULT 0,
  messages INTEGER NOT NULL DEFAULT 0, voice INTEGER NOT NULL DEFAULT 0,
  xp_at INTEGER NOT NULL DEFAULT 0, daily_at INTEGER NOT NULL DEFAULT 0, streak INTEGER NOT NULL DEFAULT 0,
  voyage_at INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (guild, user));
CREATE INDEX IF NOT EXISTS members_xp ON members (guild, xp DESC);
CREATE TABLE IF NOT EXISTS cases (
  id INTEGER PRIMARY KEY AUTOINCREMENT, guild TEXT, user TEXT, moderator TEXT, type TEXT, reason TEXT,
  at INTEGER, expires INTEGER);
CREATE INDEX IF NOT EXISTS cases_user ON cases (guild, user);
CREATE TABLE IF NOT EXISTS tickets (
  channel TEXT PRIMARY KEY, guild TEXT, user TEXT, subject TEXT, claimed_by TEXT, opened_at INTEGER);
CREATE TABLE IF NOT EXISTS giveaways (
  message TEXT PRIMARY KEY, guild TEXT, channel TEXT, host TEXT, prize TEXT, winners INTEGER, role TEXT,
  ends_at INTEGER, ended INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS entries (message TEXT, user TEXT, PRIMARY KEY (message, user));
CREATE TABLE IF NOT EXISTS suggestions (
  message TEXT PRIMARY KEY, guild TEXT, user TEXT, text TEXT, status TEXT NOT NULL DEFAULT 'open', decided_by TEXT);
CREATE TABLE IF NOT EXISTS votes (message TEXT, user TEXT, vote INTEGER, PRIMARY KEY (message, user));
CREATE TABLE IF NOT EXISTS stars (source TEXT PRIMARY KEY, guild TEXT, post TEXT);
CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, user TEXT, channel TEXT, text TEXT, at INTEGER);
CREATE TABLE IF NOT EXISTS announcements (
  id INTEGER PRIMARY KEY AUTOINCREMENT, guild TEXT, channel TEXT, author TEXT, title TEXT, body TEXT, image TEXT,
  role TEXT, at INTEGER);
CREATE TABLE IF NOT EXISTS tags (guild TEXT, name TEXT, text TEXT, uses INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (guild, name));
CREATE TABLE IF NOT EXISTS shop (guild TEXT, role TEXT, price INTEGER, PRIMARY KEY (guild, role));
CREATE TABLE IF NOT EXISTS cabins (channel TEXT PRIMARY KEY, guild TEXT, owner TEXT);
CREATE TABLE IF NOT EXISTS afk (guild TEXT, user TEXT, text TEXT, at INTEGER, PRIMARY KEY (guild, user));
`);

const cache = new Map();
const prepare = (sql) => {
  if (!cache.has(sql)) cache.set(sql, sqlite.prepare(sql));
  return cache.get(sql);
};
export const run = (sql, ...args) => prepare(sql).run(...args);
export const get = (sql, ...args) => prepare(sql).get(...args);
export const all = (sql, ...args) => prepare(sql).all(...args);

// ---- Settings: one JSON object per server, with these defaults ----
export const defaults = {
  channels: {},          // log, welcome, levels, suggestions, starboard, tickets (category), cabins (voice hub)
  staffRole: null,
  memberRole: null,
  verify: false,         // true: members press a button for memberRole. false: it is given on joining.
  levelRoles: {},        // { level: roleId }
  noXpChannels: [],
  xpRate: 1,
  starThreshold: 3,
  automod: { spam: true, invites: true, mentions: true, caps: false, raid: true, links: false },
  bannedWords: [],
};

export function settings(guild) {
  const saved = JSON.parse(get('SELECT data FROM settings WHERE guild = ?', guild)?.data ?? '{}');
  return {
    ...structuredClone(defaults), ...saved,
    automod: { ...defaults.automod, ...saved.automod },
  };
}

export function updateSettings(guild, change) {
  const next = settings(guild);
  change(next);
  run('INSERT INTO settings VALUES (?, ?) ON CONFLICT (guild) DO UPDATE SET data = excluded.data', guild, JSON.stringify(next));
  return next;
}

// ---- Members ----
export function member(guild, user) {
  run('INSERT OR IGNORE INTO members (guild, user) VALUES (?, ?)', guild, user);
  return get('SELECT * FROM members WHERE guild = ? AND user = ?', guild, user);
}

export function addBerries(guild, user, amount) {
  member(guild, user);
  run('UPDATE members SET berries = berries + ? WHERE guild = ? AND user = ?', amount, guild, user);
}

/** Takes berries only if the member has enough. Returns whether it did. */
export function spendBerries(guild, user, amount) {
  return run('UPDATE members SET berries = berries - ? WHERE guild = ? AND user = ? AND berries >= ?',
    amount, guild, user, amount).changes === 1;
}

export const rankOf = (guild, xp) =>
  get('SELECT COUNT(*) + 1 AS rank FROM members WHERE guild = ? AND xp > ?', guild, xp).rank;
