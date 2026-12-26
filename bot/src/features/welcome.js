import { ActionRowBuilder, AttachmentBuilder, ButtonBuilder, ButtonStyle, Events } from 'discord.js';
import { settings } from '../db.js';
import { welcomeCard } from '../cards.js';
import { assertAssignable, channelFor, embed, quiet, UserError } from '../util.js';

export const verifyPanel = () => ({
  embeds: [embed('Read the rules, then press the button to see the rest of the server.').setTitle('Come aboard')],
  components: [new ActionRowBuilder().addComponents(
    new ButtonBuilder().setCustomId('verify').setLabel('I agree to the rules').setStyle(ButtonStyle.Success))],
});

export default {
  on: {
    async [Events.GuildMemberAdd](member) {
      if (member.user.bot) return;
      const { memberRole, verify } = settings(member.guild.id);
      const role = member.guild.roles.cache.get(memberRole);
      if (role?.editable && !verify) await member.roles.add(role, 'Joined');
      const channel = channelFor(member.guild, 'welcome');
      if (!channel) return;
      const card = await welcomeCard({
        name: member.displayName, avatar: member.displayAvatarURL({ extension: 'png', size: 256 }),
        server: member.guild.name, count: member.guild.memberCount,
      });
      await channel.send({
        content: `${member}`, allowedMentions: { users: [member.id] },
        files: [new AttachmentBuilder(card, { name: 'welcome.png', description: `Welcome, ${member.displayName}` })],
      });
    },
  },
  components: {
    async verify(i) {
      const role = i.guild.roles.cache.get(settings(i.guildId).memberRole);
      if (!role) throw new UserError('The member role is not set. Please tell the staff.');
      if (i.member.roles.cache.has(role.id)) throw new UserError('You are already aboard.');
      assertAssignable(role);
      await i.member.roles.add(role, 'Agreed to the rules');
      await i.reply(quiet('Welcome aboard!'));
    },
  },
};
