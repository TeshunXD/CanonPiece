import { ActionRowBuilder, ButtonBuilder, ButtonStyle, PermissionFlagsBits, SlashCommandBuilder } from 'discord.js';
import { all, get, run } from '../db.js';
import { duration, embed, quiet, UserError, when } from '../util.js';

const count = (message) => get('SELECT COUNT(*) AS n FROM entries WHERE message = ?', message).n;

function view(g, winners) {
  const lines = [`Winners: **${g.winners}** · Hosted by <@${g.host}>`];
  if (g.role) lines.push(`You need <@&${g.role}> to enter.`);
  lines.push(winners ? `Ended ${when(g.ends_at)}\n\n${winners.length ? `**Won by ${winners.map((id) => `<@${id}>`).join(', ')}**` : 'Nobody could be drawn.'}` : `Ends ${when(g.ends_at)}`);
  return {
    embeds: [embed(lines.join('\n')).setTitle(g.prize)],
    components: [new ActionRowBuilder().addComponents(new ButtonBuilder().setCustomId('giveaway').setStyle(ButtonStyle.Primary)
      .setLabel(`Enter (${count(g.message)})`).setDisabled(Boolean(winners)))],
  };
}

/** Draws winners in random order, skipping people who left or no longer have the needed role. */
async function draw(guild, g, skip = []) {
  const pool = all('SELECT user FROM entries WHERE message = ?', g.message).map((e) => e.user).filter((id) => !skip.includes(id));
  const winners = [];
  while (pool.length && winners.length < g.winners) {
    const [id] = pool.splice(Math.floor(Math.random() * pool.length), 1);
    const member = await guild.members.fetch(id).catch((error) => {
      if (error.code === 10007 || error.code === 10013) return null; // left the server
      throw error;
    });
    if (member && (!g.role || member.roles.cache.has(g.role))) winners.push(id);
  }
  return winners;
}

async function finish(client, g) {
  const guild = client.guilds.cache.get(g.guild);
  if (!guild) return;
  const channel = guild.channels.cache.get(g.channel);
  const winners = channel ? await draw(guild, g) : [];
  run('UPDATE giveaways SET ended = 1, ends_at = ? WHERE message = ?', Math.min(g.ends_at, Date.now()), g.message);
  if (!channel) return;
  const message = await channel.messages.fetch(g.message).catch(() => null);
  if (!message) return; // the giveaway was deleted, so nobody wins
  await message.edit(view({ ...g, ends_at: Math.min(g.ends_at, Date.now()) }, winners));
  await message.reply(winners.length
    ? { content: `${winners.map((id) => `<@${id}>`).join(', ')} won **${g.prize}**!`, allowedMentions: { users: winners } }
    : `Nobody could be drawn for **${g.prize}**.`);
}

const find = (i) => {
  const id = i.options.getString('message').split('/').at(-1).trim();
  const g = get('SELECT * FROM giveaways WHERE message = ? AND guild = ?', id, i.guildId);
  if (!g) throw new UserError('No giveaway found. Right-click the giveaway, choose Copy Message Link and paste it here.');
  return g;
};
const link = (o) => o.setName('message').setDescription('Link to the giveaway message').setRequired(true);

export default {
  commands: [{
    data: new SlashCommandBuilder().setName('giveaway').setDescription('Run giveaways')
      .setDefaultMemberPermissions(PermissionFlagsBits.ManageGuild)
      .addSubcommand((s) => s.setName('start').setDescription('Start a giveaway in this channel')
        .addStringOption((o) => o.setName('prize').setDescription('What people can win').setRequired(true).setMaxLength(200))
        .addStringOption((o) => o.setName('time').setDescription('How long it runs, for example 1d').setRequired(true))
        .addIntegerOption((o) => o.setName('winners').setDescription('How many winners (default 1)').setMinValue(1).setMaxValue(20))
        .addRoleOption((o) => o.setName('role').setDescription('Only people with this role can enter')))
      .addSubcommand((s) => s.setName('end').setDescription('End a giveaway now').addStringOption(link))
      .addSubcommand((s) => s.setName('reroll').setDescription('Draw new winners').addStringOption(link)),
    async run(i) {
      const action = i.options.getSubcommand();
      if (action === 'start') {
        const g = {
          message: '', guild: i.guildId, channel: i.channelId, host: i.user.id, prize: i.options.getString('prize'),
          winners: i.options.getInteger('winners') ?? 1, role: i.options.getRole('role')?.id ?? null,
          ends_at: Date.now() + duration(i.options.getString('time'), { min: 6e4 }),
        };
        const message = await i.channel.send(view(g));
        run('INSERT INTO giveaways (message, guild, channel, host, prize, winners, role, ends_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
          message.id, g.guild, g.channel, g.host, g.prize, g.winners, g.role, g.ends_at);
        return i.reply(quiet('The giveaway is live.'));
      }
      const g = find(i);
      await i.deferReply({ flags: 64 });
      if (action === 'end') {
        if (g.ended) throw new UserError('That giveaway already ended.');
        await finish(i.client, g);
        return i.editReply({ embeds: [embed('The giveaway ended.')] });
      }
      if (!g.ended) throw new UserError('That giveaway is still running.');
      const winners = await draw(i.guild, g);
      if (!winners.length) throw new UserError('Nobody could be drawn.');
      const channel = i.guild.channels.cache.get(g.channel);
      if (!channel) throw new UserError('The channel of that giveaway was deleted.');
      await channel.send({ content: `New draw: ${winners.map((id) => `<@${id}>`).join(', ')} won **${g.prize}**!`, allowedMentions: { users: winners } });
      await i.editReply({ embeds: [embed('New winners were drawn.')] });
    },
  }],
  components: {
    async giveaway(i) {
      const g = get('SELECT * FROM giveaways WHERE message = ?', i.message.id);
      if (!g || g.ended) throw new UserError('This giveaway ended.');
      if (g.role && !i.member.roles.cache.has(g.role)) throw new UserError(`You need <@&${g.role}> to enter.`);
      const left = run('DELETE FROM entries WHERE message = ? AND user = ?', g.message, i.user.id).changes;
      if (!left) run('INSERT INTO entries VALUES (?, ?)', g.message, i.user.id);
      await i.update(view(g));
      await i.followUp(quiet(left ? 'You left the giveaway.' : 'You are in. Good luck! Press the button again to leave.'));
    },
  },
  async everyTick(client) {
    for (const g of all('SELECT * FROM giveaways WHERE ended = 0 AND ends_at <= ?', Date.now())) {
      await finish(client, g).catch((error) => console.error('Giveaway, will retry:', error.message));
    }
  },
};
