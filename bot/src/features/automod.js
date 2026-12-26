import { Events } from 'discord.js';
import { settings } from '../db.js';
import { colors, embed, isStaff, log } from '../util.js';
import { record } from './moderation.js';

const MINUTE = 6e4;
const invite = /(?:discord(?:app)?\.com\/invite|discord\.gg)\/[\w-]+/i;
const link = /https?:\/\/\S+/i;
const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** The first rule that a message breaks, or null. Spam is counted separately. */
export function broken({ content, mentions = 0 }, { automod, bannedWords }) {
  if (bannedWords.some((word) => new RegExp(`(?<![\\p{L}\\p{N}])${escape(word)}(?![\\p{L}\\p{N}])`, 'iu').test(content))) return 'a banned word';
  if (automod.invites && invite.test(content)) return 'a Discord invite';
  if (automod.links && link.test(content)) return 'a link';
  if (automod.mentions && mentions > 5) return 'too many mentions';
  if (automod.caps) {
    const letters = content.match(/\p{L}/gu) ?? [];
    const upper = content.match(/\p{Lu}/gu) ?? [];
    if (letters.length >= 15 && upper.length / letters.length > 0.8) return 'mostly capital letters';
  }
  return null;
}

/** Counts events per key inside a sliding window. */
export class Window {
  #seen = new Map();
  constructor(ms) { this.ms = ms; }
  hit(key, now = Date.now()) {
    const recent = (this.#seen.get(key) ?? []).filter((at) => now - at < this.ms);
    recent.push(now);
    this.#seen.set(key, recent);
    return recent.length;
  }
  clear(key) { this.#seen.delete(key); }
  sweep(now = Date.now()) {
    for (const [key, times] of this.#seen) if (now - times.at(-1) >= this.ms) this.#seen.delete(key);
  }
}

const messages = new Window(5000);
const strikes = new Window(10 * MINUTE);
const joins = new Window(10_000);
const raids = new Map(); // guild id → when the raid protection ends

async function check(message) {
  if (isStaff(message.member)) return;
  const config = settings(message.guildId);
  const key = `${message.guildId}:${message.author.id}`;
  const mentions = message.mentions.users.size + message.mentions.roles.size;
  let rule = broken({ content: message.content, mentions }, config);
  if (!rule && config.automod.spam && !message.editedTimestamp && messages.hit(key) > 6) rule = 'spam';
  if (!rule) return;

  await message.delete().catch(() => null); // someone else may have deleted it first
  const count = strikes.hit(key);
  if (count === 1) {
    const note = await message.channel.send({
      content: `${message.author}`, embeds: [embed(`Your message was removed: ${rule}.`, colors.red)], allowedMentions: { users: [message.author.id] },
    }).catch(() => null);
    if (note) setTimeout(() => note.delete().catch(() => null), 8000).unref();
  }
  if (count >= 3 && message.member.moderatable) {
    strikes.clear(key);
    await message.member.timeout(10 * MINUTE, `Automod: ${rule}`);
    await record(message.guild, {
      user: message.author, moderator: message.client.user, type: 'timeout',
      reason: `Automod removed 3 messages in 10 minutes. The last one: ${rule}`, expires: Date.now() + 10 * MINUTE,
    });
  } else {
    await log(message.guild, { embeds: [embed(`Removed a message from ${message.author} in ${message.channel}: ${rule}.\n>>> ${message.content.slice(0, 900)}`, colors.red)] });
  }
  return 'stop'; // no XP or replies for a removed message
}

export default {
  on: {
    [Events.MessageCreate]: check,
    async [Events.MessageUpdate](before, message) {
      if (message.partial || !message.guild || !message.member || message.author.bot || before.content === message.content) return;
      return check(message);
    },
    async [Events.GuildMemberAdd](member) {
      const { guild } = member;
      if (!settings(guild.id).automod.raid || member.user.bot) return;
      if (joins.hit(guild.id) >= 8 && !(raids.get(guild.id) > Date.now())) {
        raids.set(guild.id, Date.now() + 10 * MINUTE);
        await log(guild, { embeds: [embed('**Possible raid:** 8 people joined within 10 seconds. For the next 10 minutes, everyone who joins is timed out for an hour. Turn this off with `/config automod`.', colors.red)] });
      }
      if (raids.get(guild.id) > Date.now() && member.moderatable) await member.timeout(60 * MINUTE, 'Raid protection');
    },
  },
  everyMinute() {
    for (const window of [messages, strikes, joins]) window.sweep();
  },
};
