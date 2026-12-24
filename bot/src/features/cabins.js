// Private voice rooms: joining the hub channel makes a room, and it is deleted when everyone has left.
import { ChannelType, Events, PermissionFlagsBits as P, SlashCommandBuilder } from 'discord.js';
import { all, get, run, settings } from '../db.js';
import { clip, embed, UserError } from '../util.js';

async function removeIfEmpty(channel) {
  if (!channel || channel.members.size || !get('SELECT 1 FROM cabins WHERE channel = ?', channel.id)) return;
  await channel.delete('Everyone left').catch((error) => { if (error.code !== 10003) throw error; }); // 10003: already deleted
  run('DELETE FROM cabins WHERE channel = ?', channel.id);
}

export default {
  commands: [{
    data: new SlashCommandBuilder().setName('cabin').setDescription('Change your private voice room')
      .addSubcommand((s) => s.setName('name').setDescription('Rename it').addStringOption((o) => o.setName('name').setDescription('New name').setRequired(true).setMaxLength(60)))
      .addSubcommand((s) => s.setName('limit').setDescription('Limit how many people fit').addIntegerOption((o) => o.setName('people').setDescription('0 means no limit').setRequired(true).setMinValue(0).setMaxValue(99)))
      .addSubcommand((s) => s.setName('lock').setDescription('Stop new people from joining'))
      .addSubcommand((s) => s.setName('unlock').setDescription('Let anyone join'))
      .addSubcommand((s) => s.setName('invite').setDescription('Let one person join while it is locked').addUserOption((o) => o.setName('member').setDescription('Who').setRequired(true))),
    async run(i) {
      const channel = i.member.voice.channel;
      const cabin = channel && get('SELECT * FROM cabins WHERE channel = ?', channel.id);
      if (!cabin || cabin.owner !== i.user.id) throw new UserError('Join your own room first. You get one by joining the "New cabin" voice channel.');
      await i.deferReply({ flags: 64 });
      const { everyone } = i.guild.roles;
      const done = {
        name: async () => { await channel.setName(i.options.getString('name')); return 'Renamed.'; },
        limit: async () => { await channel.setUserLimit(i.options.getInteger('people')); return 'The limit is changed.'; },
        lock: async () => { await channel.permissionOverwrites.edit(everyone, { Connect: false }); return 'Your room is locked.'; },
        unlock: async () => { await channel.permissionOverwrites.edit(everyone, { Connect: null }); return 'Anyone can join.'; },
        invite: async () => {
          const user = i.options.getUser('member');
          await channel.permissionOverwrites.edit(user, { Connect: true, ViewChannel: true });
          return `${user} can join.`;
        },
      };
      await i.editReply({ embeds: [embed(await done[i.options.getSubcommand()]())] });
    },
  }],
  on: {
    async [Events.VoiceStateUpdate](before, after) {
      if (before.channelId === after.channelId) return;
      const { guild, member, channel } = after;
      if (channel && channel.id === settings(guild.id).channels.cabins && !member.user.bot) {
        const access = { allow: [P.ViewChannel, P.Connect] };
        const cabin = await guild.channels.create({
          name: clip(`${member.displayName}'s cabin`, 100), type: ChannelType.GuildVoice, parent: channel.parent,
          permissionOverwrites: [...channel.permissionOverwrites.cache.values(), { id: member.id, ...access }, { id: guild.client.user.id, allow: [...access.allow, P.ManageChannels, P.MoveMembers] }],
        });
        run('INSERT INTO cabins VALUES (?, ?, ?)', cabin.id, guild.id, member.id);
        await member.voice.setChannel(cabin).catch(() => removeIfEmpty(cabin)); // they left before the room was ready
      }
      await removeIfEmpty(before.channel);
    },
  },
  // Also catches rooms that emptied while the bot was offline.
  async everyMinute(client) {
    for (const { channel, guild } of all('SELECT * FROM cabins')) {
      if (!client.guilds.cache.has(guild)) continue;
      const found = client.channels.cache.get(channel);
      if (found) await removeIfEmpty(found);
      else run('DELETE FROM cabins WHERE channel = ?', channel);
    }
  },
};
