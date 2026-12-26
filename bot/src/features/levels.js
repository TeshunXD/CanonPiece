import { AttachmentBuilder, Events, PermissionFlagsBits, SlashCommandBuilder } from 'discord.js';
import { all, get, member, rankOf, run, settings } from '../db.js';
import { bounty, progress } from '../levels.js';
import { wantedPoster } from '../cards.js';
import { berries, channelFor, embed, number, quiet, UserError } from '../util.js';

const COOLDOWN = 60_000;

/** Adds XP, then gives level roles and announces a level-up. `fallback` is used if no level channel is set. */
export async function award(target, amount, fallback) {
  const { guild } = target;
  const before = member(guild.id, target.id).xp;
  const after = Math.max(0, before + amount);
  run('UPDATE members SET xp = ? WHERE guild = ? AND user = ?', after, guild.id, target.id);
  const { level } = progress(after);
  if (level <= progress(before).level) return;

  const earned = Object.entries(settings(guild.id).levelRoles)
    .filter(([needed]) => needed <= level).map(([, id]) => guild.roles.cache.get(id))
    .filter((role) => role?.editable && !target.roles.cache.has(role.id));
  if (earned.length) await target.roles.add(earned, `Reached level ${level}`);

  const channel = channelFor(guild, 'levels') ?? fallback;
  const roles = earned.length ? `\nNew role: ${earned.join(', ')}` : '';
  await channel?.send({
    content: `${target}`,
    embeds: [embed(`**Level ${level}!** Your bounty is now **${berries(bounty(after))}**.${roles}`)],
    allowedMentions: { users: [target.id] },
  });
}

const board = {
  bounty: { title: 'Highest bounties', column: 'xp', show: (n) => `${berries(bounty(n))} · level ${progress(n).level}` },
  berries: { title: 'Richest crew members', column: 'berries', show: berries },
  messages: { title: 'Most messages', column: 'messages', show: number },
  voice: { title: 'Most time in voice', column: 'voice', show: (n) => `${number(Math.floor(n / 60))} h ${n % 60} min` },
};

export default {
  commands: [
    {
      data: new SlashCommandBuilder().setName('bounty').setDescription('Show a wanted poster with your level and rank')
        .addUserOption((o) => o.setName('member').setDescription('Someone else')),
      async run(i) {
        const user = i.options.getUser('member') ?? i.user;
        if (user.bot) throw new UserError('Bots have no bounty.');
        await i.deferReply();
        const row = member(i.guildId, user.id);
        const shown = i.guild.members.cache.get(user.id) ?? user;
        const file = await wantedPoster({
          name: shown.displayName, avatar: shown.displayAvatarURL({ extension: 'png', size: 512 }),
          xp: row.xp, rank: rankOf(i.guildId, row.xp), messages: row.messages,
        });
        await i.editReply({ files: [new AttachmentBuilder(file, { name: 'wanted.png', description: `Wanted poster for ${shown.displayName}` })] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('leaderboard').setDescription('Show the top 10 members')
        .addStringOption((o) => o.setName('by').setDescription('What to rank by (default: bounty)')
          .addChoices(Object.keys(board).map((value) => ({ name: value, value })))),
      async run(i) {
        const { title, column, show } = board[i.options.getString('by') ?? 'bounty'];
        const rows = all(`SELECT user, ${column} AS n FROM members WHERE guild = ? AND ${column} > 0 ORDER BY n DESC LIMIT 10`, i.guildId);
        const list = rows.map((row, k) => `**${k + 1}.** <@${row.user}> · ${show(row.n)}`).join('\n');
        await i.reply({ embeds: [embed(list || 'Nobody is on the board yet.').setTitle(title)] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('xp').setDescription('Give or take XP')
        .setDefaultMemberPermissions(PermissionFlagsBits.ManageGuild)
        .addUserOption((o) => o.setName('member').setDescription('Who').setRequired(true))
        .addIntegerOption((o) => o.setName('amount').setDescription('XP to add; negative takes it away').setRequired(true)
          .setMinValue(-1_000_000).setMaxValue(1_000_000)),
      async run(i) {
        const target = i.options.getMember('member');
        if (!target || target.user.bot) throw new UserError('Pick a member of this server.');
        await award(target, i.options.getInteger('amount'), null);
        const { xp } = get('SELECT xp FROM members WHERE guild = ? AND user = ?', i.guildId, target.id);
        await i.reply(quiet(`${target} is now level ${progress(xp).level} with ${number(xp)} XP.`));
      },
    },
  ],
  on: {
    async [Events.MessageCreate](message) {
      const { noXpChannels, xpRate } = settings(message.guildId);
      const row = member(message.guildId, message.author.id);
      run('UPDATE members SET messages = messages + 1 WHERE guild = ? AND user = ?', message.guildId, message.author.id);
      if (noXpChannels.includes(message.channelId) || Date.now() - row.xp_at < COOLDOWN) return;
      run('UPDATE members SET xp_at = ? WHERE guild = ? AND user = ?', Date.now(), message.guildId, message.author.id);
      await award(message.member, Math.round((15 + Math.floor(Math.random() * 11)) * xpRate), message.channel);
    },
  },
  // Voice: 5 XP a minute while at least two people are together and can hear each other.
  async everyMinute(client) {
    for (const guild of client.guilds.cache.values()) {
      for (const channel of guild.channels.cache.values()) {
        if (!channel.isVoiceBased() || channel.id === guild.afkChannelId) continue;
        const active = [...channel.members.values()].filter((m) => !m.user.bot && !m.voice.deaf);
        if (active.length < 2) continue;
        for (const person of active) {
          member(guild.id, person.id);
          run('UPDATE members SET voice = voice + 1 WHERE guild = ? AND user = ?', guild.id, person.id);
          await award(person, Math.round(5 * settings(guild.id).xpRate), null);
        }
      }
    }
  },
};
