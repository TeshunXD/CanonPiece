import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { client, command, id, ids, memberData, message, packet, press, respond, say, send, start, submit, tick, users, wait } from './fake.js';

const { get, member, run, settings, updateSettings } = await import('../src/db.js');
const { commands } = await import('../src/registry.js');
const { mod, ann, bob, owner } = users;
const errors = [];
before(async () => {
  console.error = (...args) => errors.push(args);
  await start();
});
after(() => client.destroy());
const guild = () => client.guilds.cache.get(ids.guild);
const has = (result, method, path) => result.calls.find((c) => c.method === method && c.path.match(path));

test('setup makes channels and roles once', async () => {
  let r = await command(owner, 'setup');
  await wait(300);
  const s = settings(ids.guild);
  assert.deepEqual(Object.keys(s.channels).sort(), ['cabins', 'levels', 'log', 'starboard', 'suggestions', 'tickets', 'welcome']);
  assert.deepEqual(Object.keys(s.levelRoles), ['5', '10', '20', '35', '50']);
  assert.ok(s.staffRole);
  r = await command(owner, 'setup');
  assert.match(r.text, /already set up/);
  assert.ok(!has(r, 'POST', /channels$|roles$/));
});

test('levels: XP once a minute, level roles, poster', async () => {
  await say(ann, 'hello');
  const first = member(ids.guild, ann.id);
  assert.ok(first.xp >= 15 && first.xp <= 25);
  await say(ann, 'again');
  assert.deepEqual([member(ids.guild, ann.id).xp, member(ids.guild, ann.id).messages], [first.xp, 2]);
  const up = await command(owner, 'xp', { member: ann, amount: 1200 });
  assert.match(up.text, /Level 5!/);
  assert.ok(has(up, 'PATCH', /members/) || has(up, 'PUT', /roles/));
  const poster = await command(ann, 'bounty');
  await wait(400);
  assert.ok(poster.calls.length);
  assert.match((await command(ann, 'leaderboard')).text, new RegExp(ann.id));
});

test('berries: daily, pay and shop', async () => {
  assert.match((await command(bob, 'daily')).text, /฿500/);
  assert.match((await command(bob, 'daily')).text, /already collected/);
  assert.match((await command(bob, 'pay', { member: ann, amount: 9999 })).text, /don't have that many/);
  await command(bob, 'pay', { member: ann, amount: 200 });
  assert.equal(member(ids.guild, bob.id).berries, 300);
  assert.match((await command(owner, 'shop-admin', { role: { role: ids.modRole }, price: 5 }, 'add')).text, /staff permissions/);
  await command(owner, 'shop-admin', { role: { role: ids.vip }, price: 250 }, 'add');
  assert.match((await command(bob, 'buy', { role: { role: ids.vip } })).text, /bought/);
  assert.equal(member(ids.guild, bob.id).berries, 50);
  assert.match((await command(ann, 'buy', { role: { role: ids.vip } })).text, /costs/);
  assert.match((await command(ann, 'voyage')).text, /฿/);
});

test('moderation: warnings add up, rank is respected, temporary bans end', async () => {
  await command(mod, 'warn', { member: bob, reason: 'one' });
  await command(mod, 'warn', { member: bob, reason: 'two' });
  const third = await command(mod, 'warn', { member: bob, reason: 'three' });
  assert.match(third.text, /timed out for 1 hour/);
  assert.match((await command(mod, 'history', { member: bob })).text, /three/);
  assert.match((await command(mod, 'kick', { member: owner })).text, /server owner/);
  assert.match((await command(mod, 'timeout', { member: bob, time: 'soon' })).text, /Write the time/);
  assert.match((await command(mod, 'ban', { member: bob, time: '1h' })).text, /banned for 1 hour/);
  run("UPDATE cases SET expires = 1 WHERE type = 'ban'");
  assert.ok(has(await tick('everyMinute'), 'DELETE', /bans/));
  assert.ok(!has(await tick('everyMinute'), 'DELETE', /bans/));
});

test('automod removes invites and spam but leaves staff alone', async () => {
  const xp = member(ids.guild, bob.id).messages;
  const r = await say(bob, 'join discord.gg/abc');
  assert.ok(has(r, 'DELETE', /messages/));
  assert.equal(member(ids.guild, bob.id).messages, xp);
  assert.ok(!has(await say(mod, 'discord.gg/abc'), 'DELETE', /messages/));
  const results = [];
  for (let k = 0; k < 8; k++) results.push(await say(bob, `spam ${k}`));
  assert.deepEqual(results.map((x) => Boolean(has(x, 'DELETE', /messages/))), [false, false, false, false, false, false, true, true]);
  assert.match(results[7].text, /timed out/); // the third removed message
});

test('tickets: open, claim, close with a saved copy', async () => {
  assert.equal((await press(bob, 'ticket:ask')).calls[0].body.type, 9);
  await submit(bob, 'ticket:open', { subject: 'I need help' });
  const ticket = get('SELECT * FROM tickets WHERE user = ?', bob.id);
  assert.equal(ticket.subject, 'I need help');
  assert.match((await press(bob, 'ticket:ask')).text, /already have/);
  assert.match((await press(bob, 'ticket:claim', null, ticket.channel)).text, /Only staff/);
  assert.match((await press(mod, 'ticket:claim', null, ticket.channel)).text, /will help/);
  respond('POST', new RegExp(`${settings(ids.guild).channels.log}/messages`), { message: 'no', code: 50013 }, 403);
  assert.match((await press(mod, 'ticket:confirm', null, ticket.channel)).text, /couldn't save/);
  const closed = await press(mod, 'ticket:confirm', null, ticket.channel);
  assert.ok(closed.calls.some((c) => c.files.length === 1));
  assert.ok(has(closed, 'DELETE', new RegExp(`channels/${ticket.channel}$`)));
});

test('giveaways: enter, leave, draw, reroll', async () => {
  await command(owner, 'giveaway', { prize: 'A hat', time: '1h' }, 'start');
  const g = get('SELECT * FROM giveaways');
  await press(ann, 'giveaway', g.message);
  await press(bob, 'giveaway', g.message);
  await press(bob, 'giveaway', g.message);
  run('UPDATE giveaways SET ends_at = 1');
  const r = await tick('everyTick');
  assert.match(r.text, new RegExp(`<@${ann.id}> won \\*\\*A hat`));
  assert.equal((await tick('everyTick')).calls.length, 0);
  assert.match((await command(owner, 'giveaway', { message: g.message }, 'reroll')).text, /New draw/);
});

test('suggestions: one vote each, staff decide', async () => {
  await command(ann, 'suggest', { idea: 'More emoji' });
  const s = get('SELECT * FROM suggestions');
  await press(bob, 'suggest:up', s.message);
  await press(bob, 'suggest:down', s.message);
  assert.deepEqual({ ...get('SELECT COUNT(*) AS n, SUM(vote) AS sum FROM votes') }, { n: 1, sum: -1 });
  assert.match((await press(bob, 'suggest:approved', s.message)).text, /Only staff/);
  assert.match((await press(mod, 'suggest:approved', s.message)).text, /Approved/);
  assert.match((await press(ann, 'suggest:up', s.message)).text, /closed/);
});

test('starboard posts once and then updates', async () => {
  updateSettings(ids.guild, (s) => { s.starThreshold = 1; });
  const { message: m } = await say(mod, 'What a scene');
  const star = { user_id: bob.id, channel_id: ids.general, message_id: m.id, guild_id: ids.guild, member: memberData(bob), emoji: { id: null, name: '⭐' }, burst: false, type: 0 };
  respond('GET', /reactions/, [bob]);
  const first = await send('MESSAGE_REACTION_ADD', star);
  assert.match(first.text, /⭐ \*\*1\*\*/);
  respond('GET', /reactions/, [bob, ann]);
  const second = await send('MESSAGE_REACTION_ADD', { ...star, user_id: ann.id, member: memberData(ann) });
  assert.ok(has(second, 'PATCH', /messages/) && !has(second, 'POST', /messages/));
});

test('welcome card, member role and rules button', async () => {
  await command(owner, 'config', { role: { role: ids.vip } }, 'member-role');
  const newcomer = { id: id(), username: 'Newbie', global_name: 'Newbie', discriminator: '0', avatar: null };
  users.newbie = newcomer;
  const from = send('GUILD_MEMBER_ADD', { ...memberData(newcomer), guild_id: ids.guild });
  await from; await wait(400);
  assert.ok(guild().members.cache.get(newcomer.id));
  await command(owner, 'config', { role: { role: ids.vip }, 'needs-rules-button': true }, 'member-role');
  assert.match((await command(owner, 'panel', { type: 'verify' })).text, /Come aboard/);
  await press(newcomer, 'verify');
});

test('private voice rooms are made and removed', async () => {
  const hub = settings(ids.guild).channels.cabins;
  const voice = (channel_id) => ({ guild_id: ids.guild, channel_id, user_id: ann.id, member: memberData(ann), session_id: 's', deaf: false, mute: false, self_deaf: false, self_mute: false, suppress: false });
  await send('VOICE_STATE_UPDATE', voice(hub));
  const cabin = get('SELECT * FROM cabins');
  assert.equal(cabin.owner, ann.id);
  await send('VOICE_STATE_UPDATE', voice(cabin.channel));
  assert.match((await command(ann, 'cabin', {}, 'lock')).text, /locked/);
  assert.match((await command(bob, 'cabin', {}, 'lock')).text, /own room first/);
  assert.ok(has(await send('VOICE_STATE_UPDATE', voice(null)), 'DELETE', new RegExp(cabin.channel)));
  assert.equal(get('SELECT * FROM cabins'), undefined);
});

test('role panel toggles roles and refuses staff roles', async () => {
  assert.match((await command(owner, 'role-panel', { title: 'Pings', role1: { role: ids.modRole } })).text, /staff permissions/);
  assert.match((await command(owner, 'role-panel', { title: 'Pings', role1: { role: ids.vip } })).text, /posted/);
  assert.match((await press(ann, `role:${ids.vip}`)).text, /You now have/);
  assert.match((await press(ann, `role:${ids.modRole}`)).text, /staff permissions/);
});

test('tags, reminders, away and announcements', async () => {
  await command(mod, 'tag-admin', { name: 'FAQ', text: 'Read this' }, 'save');
  assert.match((await command(ann, 'tag', { name: 'faq' })).text, /Read this/);
  await command(ann, 'remind', { in: '10m', about: 'dinner' });
  run('UPDATE reminders SET at = 1');
  assert.match((await tick('everyTick')).text, /dinner/);
  await command(owner, 'afk', { reason: 'sleeping' });
  assert.match((await say(mod, `<@${owner.id}>`, { mentions: [{ ...owner, }] })).text, /sleeping/);
  assert.match((await say(owner, 'back')).text, /Welcome back/);
  assert.equal((await command(owner, 'announce', { channel: { channel: ids.general }, in: '1h' })).calls[0].body.type, 9);
  await submit(owner, `announce:${ids.general}::3600000`, { title: 'News', body: 'Big news', image: '' });
  run('UPDATE announcements SET at = 1');
  assert.match((await tick('everyTick')).text, /Big news/);
  assert.match((await submit(owner, `announce:${ids.general}:${ids.vip}:0`, { title: 'Now', body: 'x', image: '' })).text, new RegExp(`<@&${ids.vip}>`));
});

test('logs show edits and deletions', async () => {
  const { message: m } = await say(ann, 'first text');
  assert.match((await send('MESSAGE_UPDATE', { ...m, content: 'second text', edited_timestamp: new Date().toISOString() })).text, /first text/);
  assert.match((await send('MESSAGE_DELETE', { id: m.id, channel_id: m.channel_id, guild_id: ids.guild })).text, /second text/);
});

test('trivia: one winner', async () => {
  const r = await command(ann, 'trivia');
  assert.match(r.text, /First right answer/);
  assert.match((await press(bob, 'trivia:0', 'gone')).text, /over/);
});

test('the remaining commands answer', async () => {
  const usual = [
    ['help'], ['server'], ['user', { member: ann }], ['balance'], ['shop'], ['config', {}, 'view'], ['slowmode', { seconds: 5 }], ['lock'], ['unlock'],
    ['purge', { count: 5 }], ['unban', { member: bob }], ['delete-case', { case: 1 }], ['config', { rule: 'caps', on: true }, 'automod'],
    ['config', { word: 'bad' }, 'banned-word'], ['config', { rate: 2 }, 'xp'], ['config', { count: 4 }, 'stars'], ['config', { role: { role: ids.modRole } }, 'staff-role'],
    ['config', { level: 7, role: { role: ids.vip } }, 'level-role'], ['config', { for: 'log', channel: { channel: ids.general } }, 'channel'], ['panel', { type: 'tickets' }],
  ];
  for (const [name, options, sub] of usual) {
    const r = await command(owner, name, options, sub);
    assert.ok(r.text, name);
    assert.doesNotMatch(r.text, /went wrong/, name);
  }
});

test('command definitions fit Discord limits and nothing failed on the way', () => {
  assert.ok(commands.size <= 100);
  for (const { data } of commands.values()) assert.ok(JSON.stringify(data).length < 8000, data.name);
  assert.deepEqual(errors.map((e) => e.map(String)), [['Log channel:', 'no']]);
});
