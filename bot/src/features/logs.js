import { Events } from 'discord.js';
import { settings } from '../db.js';
import { clip, colors, embed, log, when } from '../util.js';

export default {
  on: {
    async [Events.MessageDelete](message) {
      if (message.partial || !message.guild || message.author.bot) return; // too old: Discord no longer tells us the text
      if (message.channelId === settings(message.guildId).channels.log) return;
      const files = message.attachments.map((file) => file.name).join(', ');
      await log(message.guild, {
        embeds: [embed(`Message from ${message.author} deleted in ${message.channel}\n>>> ${clip(message.content || '(no text)', 1500)}`, colors.red)
          .setFooter(files ? { text: clip(`Files: ${files}`, 500) } : null).setTimestamp()],
      });
    },
    async [Events.MessageUpdate](before, after) {
      if (before.partial || !after.guild || after.author.bot || before.content === after.content) return;
      await log(after.guild, {
        embeds: [embed(`[Message](${after.url}) from ${after.author} edited in ${after.channel}`)
          .addFields({ name: 'Before', value: clip(before.content || '(no text)', 1000) }, { name: 'After', value: clip(after.content || '(no text)', 1000) }).setTimestamp()],
      });
    },
    async [Events.GuildMemberAdd](member) {
      const young = Date.now() - member.user.createdTimestamp < 7 * 864e5 ? '\n**New account.**' : '';
      await log(member.guild, { embeds: [embed(`${member} (${member.user.username}) joined. Account made ${when(member.user.createdTimestamp)}.${young}`, colors.green)] });
    },
    async [Events.GuildMemberRemove](member) {
      const joined = member.joinedTimestamp ? ` They joined ${when(member.joinedTimestamp)}.` : '';
      await log(member.guild, { embeds: [embed(`${member} (${member.user.username}) left.${joined}`, colors.red)] });
    },
    async [Events.GuildMemberUpdate](before, after) {
      if (before.partial) return;
      const added = after.roles.cache.filter((role) => !before.roles.cache.has(role.id));
      const removed = before.roles.cache.filter((role) => !after.roles.cache.has(role.id));
      const lines = [];
      if (added.size) lines.push(`Added: ${[...added.values()].join(', ')}`);
      if (removed.size) lines.push(`Removed: ${[...removed.values()].join(', ')}`);
      if (before.nickname !== after.nickname) lines.push(`Nickname: ${before.nickname ?? '(none)'} → ${after.nickname ?? '(none)'}`);
      if (lines.length) await log(after.guild, { embeds: [embed(`${after} changed\n${lines.join('\n')}`)] });
    },
  },
};
