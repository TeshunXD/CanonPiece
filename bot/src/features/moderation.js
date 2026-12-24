import { ChannelType, PermissionFlagsBits as P, SlashCommandBuilder } from 'discord.js';
import { all, get, run } from '../db.js';
import { clip, colors, duration, embed, log, quiet, UserError, when, words } from '../util.js';

const DAY = 864e5;
const past = { warn: 'warned', timeout: 'timed out', untimeout: 'released from timeout', kick: 'kicked', ban: 'banned', unban: 'unbanned', automod: 'stopped by automod' };

/** Records a case and posts it to the staff log. */
export async function record(guild, { user, moderator, type, reason, expires = null }) {
  const id = Number(run('INSERT INTO cases (guild, user, moderator, type, reason, at, expires) VALUES (?, ?, ?, ?, ?, ?, ?)',
    guild.id, user.id, moderator.id, type, reason, Date.now(), expires).lastInsertRowid);
  await log(guild, {
    embeds: [embed(`${user} (\`${user.id}\`) was **${past[type]}**${expires ? ` until ${when(expires, 'f')}` : ''}.\n**Reason:** ${reason}`,
      type.startsWith('un') ? colors.green : colors.red)
      .setFooter({ text: `Case ${id} · by ${moderator.displayName}` }).setTimestamp()],
  });
  return id;
}

/** Tells the member by DM. Many people have DMs closed, so a failure is fine. */
const tell = (user, guild, text) => user.send({ embeds: [embed(text, colors.red).setFooter({ text: guild.name })] }).catch(() => null);

function assertBelow(i, target, can) {
  if (target.id === i.user.id) throw new UserError("You can't do that to yourself.");
  if (target.id === i.guild.ownerId) throw new UserError("You can't do that to the server owner.");
  if (i.user.id !== i.guild.ownerId && target.roles.highest.comparePositionTo(i.member.roles.highest) >= 0) {
    throw new UserError(`${target} has the same role as you or a higher one.`);
  }
  if (!can) throw new UserError(`${target} is above my own role. Move my role higher in Server Settings → Roles.`);
}

const base = (name, description, permission) => new SlashCommandBuilder().setName(name).setDescription(description).setDefaultMemberPermissions(permission);
const who = (o) => o.setName('member').setDescription('Who').setRequired(true);
const why = (o) => o.setName('reason').setDescription('Shown to the member and saved in their history').setMaxLength(400);
const reasonOf = (i) => i.options.getString('reason') ?? 'No reason given';
const present = (i) => {
  const target = i.options.getMember('member');
  if (!target) throw new UserError("That person isn't in the server.");
  return target;
};

export default {
  commands: [
    {
      data: base('warn', 'Warn a member (3 warnings: 1 hour timeout, 5: 1 day)', P.ModerateMembers).addUserOption(who).addStringOption(why),
      async run(i) {
        const target = present(i), reason = reasonOf(i);
        assertBelow(i, target, true);
        await i.deferReply({ flags: 64 });
        const id = await record(i.guild, { user: target.user, moderator: i.user, type: 'warn', reason });
        const { n } = get("SELECT COUNT(*) AS n FROM cases WHERE guild = ? AND user = ? AND type = 'warn' AND at > ?", i.guildId, target.id, Date.now() - 30 * DAY);
        const ms = n >= 5 ? DAY : n >= 3 ? DAY / 24 : 0;
        await tell(target.user, i.guild, `You were warned: ${reason}`);
        let extra = '';
        if (ms && target.moderatable) {
          await target.timeout(ms, `${n} warnings in 30 days`);
          await record(i.guild, { user: target.user, moderator: i.client.user, type: 'timeout', reason: `${n} warnings in 30 days`, expires: Date.now() + ms });
          extra = ` They were also timed out for ${words(ms)}.`;
        }
        await i.editReply({ embeds: [embed(`${target} was warned (case ${id}). Warnings in the last 30 days: **${n}**.${extra}`)] });
      },
    },
    {
      data: base('timeout', 'Stop a member from talking for a while', P.ModerateMembers).addUserOption(who)
        .addStringOption((o) => o.setName('time').setDescription('For example 10m, 2h or 1d (28 days at most)').setRequired(true)).addStringOption(why),
      async run(i) {
        const target = present(i), reason = reasonOf(i);
        const ms = duration(i.options.getString('time'), { max: 28 * DAY });
        assertBelow(i, target, target.moderatable);
        await i.deferReply({ flags: 64 });
        await target.timeout(ms, reason);
        await record(i.guild, { user: target.user, moderator: i.user, type: 'timeout', reason, expires: Date.now() + ms });
        await tell(target.user, i.guild, `You were timed out for ${words(ms)}: ${reason}`);
        await i.editReply({ embeds: [embed(`${target} was timed out for ${words(ms)}.`)] });
      },
    },
    {
      data: base('untimeout', "End a member's timeout", P.ModerateMembers).addUserOption(who).addStringOption(why),
      async run(i) {
        const target = present(i);
        if (!target.isCommunicationDisabled()) throw new UserError(`${target} isn't timed out.`);
        assertBelow(i, target, target.moderatable);
        await i.deferReply({ flags: 64 });
        await target.timeout(null, reasonOf(i));
        await record(i.guild, { user: target.user, moderator: i.user, type: 'untimeout', reason: reasonOf(i) });
        await i.editReply({ embeds: [embed(`${target} can talk again.`)] });
      },
    },
    {
      data: base('kick', 'Remove a member; they can join again', P.KickMembers).addUserOption(who).addStringOption(why),
      async run(i) {
        const target = present(i), reason = reasonOf(i);
        assertBelow(i, target, target.kickable);
        await i.deferReply({ flags: 64 });
        await tell(target.user, i.guild, `You were kicked: ${reason}`);
        await target.kick(reason);
        await record(i.guild, { user: target.user, moderator: i.user, type: 'kick', reason });
        await i.editReply({ embeds: [embed(`${target.user} was kicked.`)] });
      },
    },
    {
      data: base('ban', 'Ban someone, forever or for a while', P.BanMembers).addUserOption(who)
        .addStringOption((o) => o.setName('time').setDescription('Unban them after this long, for example 7d'))
        .addIntegerOption((o) => o.setName('delete-days').setDescription('Also delete their messages from this many days').setMinValue(0).setMaxValue(7))
        .addStringOption(why),
      async run(i) {
        const user = i.options.getUser('member'), target = i.options.getMember('member'), reason = reasonOf(i);
        const time = i.options.getString('time');
        const ms = time && duration(time, { min: 6e4 });
        if (target) assertBelow(i, target, target.bannable);
        await i.deferReply({ flags: 64 });
        const until = ms ? ` for ${words(ms)}` : '';
        if (target) await tell(user, i.guild, `You were banned${until}: ${reason}`);
        await i.guild.bans.create(user, { reason, deleteMessageSeconds: (i.options.getInteger('delete-days') ?? 0) * 86400 });
        run("UPDATE cases SET expires = NULL WHERE guild = ? AND user = ? AND type = 'ban'", i.guildId, user.id); // the newest ban decides when it ends
        await record(i.guild, { user, moderator: i.user, type: 'ban', reason, expires: ms ? Date.now() + ms : null });
        await i.editReply({ embeds: [embed(`${user} was banned${until}.`)] });
      },
    },
    {
      data: base('unban', 'Lift a ban', P.BanMembers)
        .addUserOption((o) => o.setName('member').setDescription("The person's user ID").setRequired(true)).addStringOption(why),
      async run(i) {
        const user = i.options.getUser('member');
        await i.deferReply({ flags: 64 });
        await i.guild.bans.remove(user, reasonOf(i)).catch((error) => {
          throw error.code === 10026 ? new UserError(`${user} isn't banned.`) : error;
        });
        run("UPDATE cases SET expires = NULL WHERE guild = ? AND user = ? AND type = 'ban'", i.guildId, user.id);
        await record(i.guild, { user, moderator: i.user, type: 'unban', reason: reasonOf(i) });
        await i.editReply({ embeds: [embed(`${user} can join again.`)] });
      },
    },
    {
      data: base('history', "Show a member's past cases", P.ModerateMembers).addUserOption(who),
      async run(i) {
        const user = i.options.getUser('member');
        const rows = all('SELECT * FROM cases WHERE guild = ? AND user = ? ORDER BY id DESC LIMIT 15', i.guildId, user.id);
        const list = rows.map((c) => `**${c.id}** · ${past[c.type]} ${when(c.at)} by <@${c.moderator}>\n${clip(c.reason, 150)}`).join('\n');
        await i.reply(quiet(`${user}\n\n${list || 'No cases.'}`));
      },
    },
    {
      data: base('delete-case', 'Delete one case, such as a mistaken warning', P.ModerateMembers)
        .addIntegerOption((o) => o.setName('case').setDescription('The case number').setRequired(true).setMinValue(1)),
      async run(i) {
        const id = i.options.getInteger('case');
        const found = get('SELECT * FROM cases WHERE guild = ? AND id = ?', i.guildId, id);
        if (!found) throw new UserError(`There is no case ${id}.`);
        if (found.type === 'ban' && found.expires) throw new UserError('That case holds the end date of a temporary ban. Use `/unban` instead.');
        run('DELETE FROM cases WHERE id = ?', id);
        await log(i.guild, { embeds: [embed(`${i.user} deleted case ${id} (<@${found.user}> ${past[found.type]}: ${found.reason}).`)] });
        await i.reply(quiet(`Case ${id} was deleted.`));
      },
    },
    {
      data: base('purge', 'Delete recent messages in this channel (up to 14 days old)', P.ManageMessages)
        .addIntegerOption((o) => o.setName('count').setDescription('How many messages to look through').setRequired(true).setMinValue(1).setMaxValue(100))
        .addUserOption((o) => o.setName('member').setDescription('Only messages from this person')),
      async run(i) {
        await i.deferReply({ flags: 64 });
        const user = i.options.getUser('member');
        const found = await i.channel.messages.fetch({ limit: i.options.getInteger('count') });
        const doomed = found.filter((m) => !m.pinned && (!user || m.author.id === user.id));
        const deleted = await i.channel.bulkDelete(doomed, true);
        await log(i.guild, { embeds: [embed(`${i.user} deleted ${deleted.size} messages in ${i.channel}${user ? ` from ${user}` : ''}.`)] });
        await i.editReply({ embeds: [embed(`Deleted ${deleted.size} messages. Pinned messages stay.`)] });
      },
    },
    {
      data: base('slowmode', 'Make members wait between messages in this channel', P.ManageChannels)
        .addIntegerOption((o) => o.setName('seconds').setDescription('0 turns it off').setRequired(true).setMinValue(0).setMaxValue(21600)),
      async run(i) {
        const seconds = i.options.getInteger('seconds');
        await i.channel.setRateLimitPerUser(seconds, `By ${i.user.username}`);
        await i.reply({ embeds: [embed(seconds ? `Slow mode is on: one message every ${words(seconds * 1000)}.` : 'Slow mode is off.')] });
      },
    },
    ...[['lock', 'Stop members from writing in this channel', false], ['unlock', 'Let members write in this channel again', null]].map(([name, text, allow]) => ({
      data: base(name, text, P.ManageChannels),
      async run(i) {
        if (i.channel.type !== ChannelType.GuildText && i.channel.type !== ChannelType.GuildAnnouncement) throw new UserError('Use this in a text channel.');
        await i.channel.permissionOverwrites.edit(i.client.user.id, { SendMessages: true });
        await i.channel.permissionOverwrites.edit(i.guild.roles.everyone, { SendMessages: allow }, { reason: `By ${i.user.username}` });
        await i.reply({ embeds: [embed(name === 'lock' ? 'This channel is locked.' : 'This channel is open again.')] });
      },
    })),
  ],
  async everyMinute(client) {
    for (const ban of all("SELECT * FROM cases WHERE type = 'ban' AND expires <= ?", Date.now())) {
      const guild = client.guilds.cache.get(ban.guild);
      if (!guild) continue;
      try {
        await guild.bans.remove(ban.user, 'The temporary ban ended');
      } catch (error) {
        if (error.code !== 10026) { console.error('Unban failed, will retry:', error.message); continue; } // 10026: already unbanned
      }
      run('UPDATE cases SET expires = NULL WHERE id = ?', ban.id);
      await log(guild, { embeds: [embed(`<@${ban.user}>'s temporary ban ended.`, colors.green)] });
    }
  },
};
