// A pretend Discord: real discord.js on our side, with canned gateway packets in and recorded REST calls out.
process.env.DB_PATH = ':memory:';
const { createBot } = await import('../src/bot.js');

let next = 1000n;
export const id = () => String((1_400_000_000_000n << 22n) + next++);
export const ids = { guild: id(), bot: id(), owner: id(), mod: id(), ann: id(), bob: id(), general: id(), botRole: id(), modRole: id(), vip: id() };
const ALL = String((1n << 53n) - 1n);

const user = (uid, username) => ({ id: uid, username, global_name: username, discriminator: '0', avatar: null, bot: uid === ids.bot });
export const users = { bot: user(ids.bot, 'CanonBot'), owner: user(ids.owner, 'Owner'), mod: user(ids.mod, 'Mod'), ann: user(ids.ann, 'Ann'), bob: user(ids.bob, 'Bob') };
const rolesOf = { [ids.bot]: [ids.botRole], [ids.mod]: [ids.modRole] };
export const memberData = (u) => ({ user: u, roles: [...(rolesOf[u.id] ?? [])], joined_at: '2026-01-01T00:00:00Z', deaf: false, mute: false, flags: 0, nick: null, avatar: null, communication_disabled_until: null });
const partial = (u) => { const { user: _, ...rest } = memberData(u); return rest; }; // Discord leaves the user out here
const role = (rid, name, position, permissions = '0') => ({ id: rid, name, position, permissions, color: 0, colors: { primary_color: 0 }, hoist: false, managed: false, mentionable: false, flags: 0 });

export const calls = [];
const overrides = [];
/** Makes the next REST call that matches answer with this. */
export const respond = (method, path, body, status = 200) => overrides.push({ method, path, body, status });
const sentMessages = new Map();

export const client = createBot({ rest: { makeRequest: request, retries: 0 } });
client.token = 'x.y.z';
client.rest.setToken('x.y.z');

export const packet = (t, d) => client.ws.handlePacket({ t, d }, { id: 0, checkReady() {} });

async function request(url, init) {
  const path = new URL(url).pathname.replace(/^\/api\/v\d+/, '');
  let body = init.body, files = [];
  if (body instanceof FormData) {
    files = [...body.entries()].filter(([, value]) => typeof value !== 'string').map(([, value]) => value);
    body = body.get('payload_json');
  }
  body = body ? JSON.parse(body) : undefined;
  const call = { method: init.method, path, body, files };
  calls.push(call);
  const at = overrides.findIndex((o) => o.method === init.method && path.match(o.path));
  if (at >= 0) {
    const [found] = overrides.splice(at, 1);
    return new Response(JSON.stringify(found.body), { status: found.status, headers: { 'content-type': 'application/json' } });
  }
  const result = reply(call);
  return new Response(result === null ? null : JSON.stringify(result), { status: result === null ? 204 : 200, headers: result === null ? {} : { 'content-type': 'application/json' } });
}

export const message = (author, content, extra = {}) => ({
  id: id(), channel_id: ids.general, guild_id: ids.guild, author, member: partial(author), content,
  timestamp: new Date().toISOString(), edited_timestamp: null, tts: false, mention_everyone: false, mentions: [], mention_roles: [],
  attachments: [], embeds: [], pinned: false, type: 0, components: [], ...extra,
});

function reply({ method, path, body }) {
  let m;
  if (method === 'POST' && (m = path.match(/^\/interactions\/\d+\/[^/]+\/callback$/))) {
    return { interaction: { id: id(), type: 2 }, resource: { type: 4, message: message(users.bot, '', { id: 'reply', ...body?.data }) } };
  }
  if ((m = path.match(/^\/channels\/(\d+)\/messages$/)) && method === 'POST') {
    const made = message(users.bot, body.content ?? '', { channel_id: m[1], embeds: body.embeds ?? [], components: body.components ?? [] });
    sentMessages.set(made.id, made);
    return made;
  }
  if ((m = path.match(/^\/channels\/(\d+)\/messages$/)) && method === 'GET') return [...sentMessages.values()].filter((x) => x.channel_id === m[1]).reverse();
  if ((m = path.match(/^\/channels\/\d+\/messages\/(\d+)$/)) && method !== 'DELETE') return { ...sentMessages.get(m[1]), ...body };
  if (/^\/webhooks\//.test(path) && method !== 'DELETE') return message(users.bot, '', body);
  if (/^\/guilds\/\d+\/channels$/.test(path)) return channel(body.name, body.type, body);
  if (/^\/guilds\/\d+\/roles$/.test(path)) return { ...role(id(), body.name, 1), ...body, permissions: '0' };
  if ((m = path.match(/^\/guilds\/\d+\/members\/(\d+)$/))) {
    const found = Object.values(users).find((u) => u.id === m[1]);
    return { ...memberData(found), ...body, roles: body?.roles ?? client.guilds.cache.get(ids.guild).members.cache.get(m[1])?.roles.cache.map((r) => r.id).filter((r) => r !== ids.guild) ?? [] };
  }
  if (/^\/users\/@me\/channels$/.test(path)) return { id: id(), type: 1, recipients: [users.ann] };
  if (/^\/channels\/\d+$/.test(path) && method === 'PATCH') return { ...channel('x', 0), ...body, id: path.split('/').at(-1) };
  if (/^\/channels\/\d+$/.test(path)) return channel('x', 0);
  if (/commands$/.test(path)) return [];
  return null;
}

const channel = (name, type = 0, extra = {}) => ({ id: id(), guild_id: ids.guild, name, type, position: 0, permission_overwrites: [], parent_id: null, nsfw: false, ...extra });
export const wait = (ms = 60) => new Promise((resolve) => setTimeout(resolve, ms));

export async function start() {
  packet('READY', { user: users.bot, guilds: [{ id: ids.guild, unavailable: true }], application: { id: ids.bot, flags: 0 } });
  packet('GUILD_CREATE', {
    id: ids.guild, name: 'CanonPiece', owner_id: ids.owner, member_count: 5, large: false, premium_subscription_count: 0,
    roles: [role(ids.guild, '@everyone', 0, String(0x400n | 0x800n | 0x10000n | 0x100000n)), role(ids.vip, 'VIP', 1), role(ids.modRole, 'Mods', 5, String((1n << 13n) | (1n << 40n) | (1n << 28n))), role(ids.botRole, 'Bot', 9, ALL)],
    channels: [{ ...channel('general'), id: ids.general }], members: Object.values(users).map(memberData),
    voice_states: [], presences: [], threads: [], emojis: [], stickers: [], features: [], stage_instances: [], guild_scheduled_events: [], soundboard_sounds: [],
  });
  client.ws.triggerClientReady();
  await wait();
  calls.length = 0;
}

const interaction = (who, type, data, extra = {}) => ({
  id: id(), application_id: ids.bot, type, token: 'tok', version: 1, guild_id: ids.guild, channel_id: ids.general,
  channel: { id: ids.general, type: 0 }, data, locale: 'en-US', guild_locale: 'en-US', app_permissions: ALL, entitlements: [], authorizing_integration_owners: {},
  member: { ...memberData(who), roles: client.guilds.cache.get(ids.guild).members.cache.get(who.id)?.roles.cache.map((r) => r.id).filter((r) => r !== ids.guild) ?? [], permissions: who === users.ann || who === users.bob ? '1024' : ALL }, ...extra,
});

async function collect(send) {
  const from = calls.length;
  send();
  await wait();
  const made = calls.slice(from);
  const texts = made.flatMap((c) => [c.body, c.body?.data]).flatMap((b) => [b?.content, ...(b?.embeds ?? []).flatMap((e) => [e.title, e.description, ...(e.fields ?? []).map((f) => f.value)])]).filter(Boolean);
  return { calls: made, text: texts.join('\n') };
}

const types = { user: 6, channel: 7, role: 8 };
/** Runs a slash command. Options: { member: users.bob, role: {role: id}, count: 3 }, with `sub` for the subcommand. */
export function command(who, name, options = {}, sub) {
  const resolved = { users: {}, members: {}, roles: {}, channels: {} };
  const guild = client.guilds.cache.get(ids.guild);
  const list = Object.entries(options).map(([key, value]) => {
    if (value?.username) {
      resolved.users[value.id] = value;
      const cached = guild.members.cache.get(value.id);
      if (cached) resolved.members[value.id] = { ...partial(value), roles: cached.roles.cache.map((r) => r.id).filter((r) => r !== ids.guild), permissions: '0' };
      return { name: key, type: types.user, value: value.id };
    }
    if (value?.role) { const r = guild.roles.cache.get(value.role); resolved.roles[r.id] = role(r.id, r.name, r.rawPosition, String(r.permissions.bitfield)); return { name: key, type: types.role, value: value.role }; }
    if (value?.channel) {
      const { name: label, type } = guild.channels.cache.get(value.channel);
      resolved.channels[value.channel] = { id: value.channel, name: label, type };
      return { name: key, type: types.channel, value: value.channel };
    }
    return { name: key, value, type: { string: 3, boolean: 5 }[typeof value] ?? (Number.isInteger(value) && key !== 'rate' ? 4 : 10) };
  });
  return collect(() => packet('INTERACTION_CREATE', interaction(who, 2, { id: id(), name, type: 1, resolved, options: sub ? [{ name: sub, type: 1, options: list }] : list })));
}

export const press = (who, custom_id, on, channel_id = ids.general) => collect(() =>
  packet('INTERACTION_CREATE', interaction(who, 3, { custom_id, component_type: 2 }, { channel_id, channel: { id: channel_id, type: 0 }, message: message(users.bot, '', { id: on ?? id(), channel_id }) })));

export const submit = (who, custom_id, fields) => collect(() => packet('INTERACTION_CREATE', interaction(who, 5, {
  custom_id, components: Object.entries(fields).map(([key, value], k) => ({ type: 18, id: k, component: { type: 4, id: 50 + k, custom_id: key, value } })),
})));

export const say = (who, content, extra) => { const m = message(who, content, extra); return collect(() => packet('MESSAGE_CREATE', m)).then((r) => ({ ...r, message: m })); };
export const send = (t, d) => collect(() => packet(t, d));
export const tick = (job) => collect(() => client.tick(job));
