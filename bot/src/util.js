import { EmbedBuilder, MessageFlags, PermissionFlagsBits } from 'discord.js';
import { settings } from './db.js';

// The site's colours (see styles.css).
export const colors = { red: 0xd8432f, straw: 0xe9c46a, ink: 0x12161c, green: 0x5a9e6f };

export const embed = (description, color = colors.straw) =>
  new EmbedBuilder().setColor(color).setDescription(description || null);

/** An error whose message is shown to the person who ran the command. */
export class UserError extends Error {}

export const quiet = (text, color) => ({ embeds: [embed(text, color)], flags: MessageFlags.Ephemeral });
export const number = (n) => n.toLocaleString('en-US');
export const berries = (n) => `฿${number(n)}`;
export const clip = (text, max) => (text.length > max ? `${text.slice(0, max - 1)}…` : text);
export const when = (ms, style = 'R') => `<t:${Math.floor(ms / 1000)}:${style}>`;

const units = { s: 1e3, m: 6e4, h: 36e5, d: 864e5, w: 6048e5 };
/** "1d12h" → milliseconds. Throws a UserError outside min..max. */
export function duration(text, { min = 1e4, max = 365 * units.d } = {}) {
  const clean = text.toLowerCase().replace(/\s+/g, '');
  if (!/^(\d+[smhdw])+$/.test(clean)) throw new UserError('Write the time like `30m`, `2h` or `1d12h`.');
  const ms = [...clean.matchAll(/(\d+)([smhdw])/g)].reduce((sum, [, n, unit]) => sum + n * units[unit], 0);
  if (ms < min) throw new UserError(`That is too short. The shortest is ${words(min)}.`);
  if (ms > max) throw new UserError(`That is too long. The longest is ${words(max)}.`);
  return ms;
}

export function words(ms) {
  const parts = [];
  for (const [unit, name] of [['d', 'day'], ['h', 'hour'], ['m', 'minute'], ['s', 'second']]) {
    const n = Math.floor(ms / units[unit]);
    if (n) parts.push(`${n} ${name}${n === 1 ? '' : 's'}`);
    ms %= units[unit];
  }
  return parts.slice(0, 2).join(' ') || 'a moment';
}

export function isStaff(member) {
  const role = settings(member.guild.id).staffRole;
  return member.permissions.has(PermissionFlagsBits.ManageMessages) || Boolean(role && member.roles.cache.has(role));
}

/** The channel saved under this setting, or undefined if it is unset or was deleted. */
export const channelFor = (guild, name) => guild.channels.cache.get(settings(guild.id).channels[name]);

/** Posts to the staff log and returns whether it worked. A failing log never breaks the action it describes. */
export async function log(guild, payload) {
  const channel = channelFor(guild, 'log');
  if (!channel) return false;
  return channel.send(payload).then(() => true, (error) => {
    console.error('Log channel:', error.message);
    return false;
  });
}

/** Throws unless the bot can hand out this role. */
export function assertAssignable(role) {
  if (role.managed || role.id === role.guild.id) throw new UserError(`${role} can't be given to members.`);
  if (!role.editable) throw new UserError(`${role} is above my own role. Move my role higher in Server Settings → Roles.`);
}

const powers = ['Administrator', 'ManageGuild', 'ManageRoles', 'ManageChannels', 'ManageMessages', 'BanMembers',
  'KickMembers', 'ModerateMembers', 'ManageWebhooks', 'MentionEveryone', 'ViewAuditLog'].map((name) => PermissionFlagsBits[name]);
/** As above, and also refuses roles with staff powers, for roles that members can get by themselves. */
export function assertSelfServe(role) {
  assertAssignable(role);
  if (role.permissions.any(powers)) throw new UserError(`${role} has staff permissions, so members can't get it by themselves.`);
}
