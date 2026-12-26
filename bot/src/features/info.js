import { SlashCommandBuilder } from 'discord.js';
import { commands } from '../registry.js';
import { embed, number, quiet, when } from '../util.js';

export default {
  commands: [
    {
      data: new SlashCommandBuilder().setName('help').setDescription('List the commands you can use'),
      async run(i) {
        const usable = [...commands.values()].filter(({ data }) => {
          const needed = data.default_member_permissions;
          return !needed || i.memberPermissions.has(BigInt(needed));
        });
        await i.reply(quiet(usable.map(({ data }) => `**/${data.name}** · ${data.description}`).join('\n')));
      },
    },
    {
      data: new SlashCommandBuilder().setName('server').setDescription('Show facts about this server'),
      async run(i) {
        const { guild } = i;
        await i.reply({ embeds: [embed(`Made ${when(guild.createdTimestamp, 'D')} · owned by <@${guild.ownerId}>`).setTitle(guild.name).setThumbnail(guild.iconURL()).addFields(
          { name: 'Members', value: number(guild.memberCount), inline: true },
          { name: 'Channels', value: number(guild.channels.cache.size), inline: true },
          { name: 'Boosts', value: number(guild.premiumSubscriptionCount ?? 0), inline: true })] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('user').setDescription('Show facts about someone')
        .addUserOption((o) => o.setName('member').setDescription('Someone else')),
      async run(i) {
        const user = i.options.getUser('member') ?? i.user;
        const member = i.guild.members.cache.get(user.id);
        const roles = member?.roles.cache.filter((role) => role.id !== i.guildId).sort((a, b) => b.position - a.position).first(20).join(' ');
        const card = embed(`${user} · \`${user.id}\``).setTitle(user.displayName).setThumbnail(user.displayAvatarURL({ size: 256 }))
          .addFields({ name: 'Account made', value: when(user.createdTimestamp, 'D'), inline: true });
        if (member?.joinedTimestamp) card.addFields({ name: 'Joined', value: when(member.joinedTimestamp, 'D'), inline: true });
        if (roles) card.addFields({ name: 'Roles', value: roles });
        await i.reply({ embeds: [card] });
      },
    },
  ],
};
