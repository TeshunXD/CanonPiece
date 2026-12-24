import { ActionRowBuilder, ButtonBuilder, ButtonStyle, PermissionFlagsBits, SlashCommandBuilder } from 'discord.js';
import { assertSelfServe, clip, embed, quiet, UserError } from '../util.js';

const slots = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
const data = new SlashCommandBuilder().setName('role-panel').setDescription('Post buttons that let members pick their own roles')
  .setDefaultMemberPermissions(PermissionFlagsBits.ManageRoles)
  .addStringOption((o) => o.setName('title').setDescription('For example: Pick your pings').setRequired(true).setMaxLength(200));
for (const n of slots) data.addRoleOption((o) => o.setName(`role${n}`).setDescription(`Role ${n}`).setRequired(n === 1));

export default {
  commands: [{
    data,
    async run(i) {
      const roles = [...new Set(slots.map((n) => i.options.getRole(`role${n}`)).filter(Boolean))];
      for (const role of roles) {
        assertSelfServe(role);
        if (i.user.id !== i.guild.ownerId && role.comparePositionTo(i.member.roles.highest) >= 0) throw new UserError(`${role} isn't below your own highest role.`);
      }
      const rows = [];
      for (let k = 0; k < roles.length; k += 5) {
        rows.push(new ActionRowBuilder().addComponents(roles.slice(k, k + 5).map((role) =>
          new ButtonBuilder().setCustomId(`role:${role.id}`).setLabel(clip(role.name, 80)).setStyle(ButtonStyle.Secondary))));
      }
      await i.channel.send({ embeds: [embed('Press a button to get a role. Press it again to remove it.').setTitle(i.options.getString('title'))], components: rows });
      await i.reply(quiet('The panel is posted.'));
    },
  }],
  components: {
    async role(i, id) {
      const role = i.guild.roles.cache.get(id);
      if (!role) throw new UserError('That role no longer exists.');
      assertSelfServe(role);
      const has = i.member.roles.cache.has(id);
      await (has ? i.member.roles.remove(role, 'Role panel') : i.member.roles.add(role, 'Role panel'));
      await i.reply(quiet(has ? `Removed ${role}.` : `You now have ${role}.`));
    },
  },
};
