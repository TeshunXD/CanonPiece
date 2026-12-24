import {
  ActionRowBuilder, AttachmentBuilder, ButtonBuilder, ButtonStyle, ChannelType, LabelBuilder, ModalBuilder,
  PermissionFlagsBits as P, TextInputBuilder, TextInputStyle,
} from 'discord.js';
import { get, run, settings } from '../db.js';
import { channelFor, clip, embed, isStaff, log, quiet, UserError, when } from '../util.js';

const button = (id, label, style = ButtonStyle.Secondary) => new ButtonBuilder().setCustomId(id).setLabel(label).setStyle(style);
const row = (...buttons) => new ActionRowBuilder().addComponents(buttons);
const opening = new Set(); // people whose ticket is being created right now

export const ticketPanel = () => ({
  embeds: [embed('Need help from the staff? Open a ticket. Only you and the staff can see it.').setTitle('Support')],
  components: [row(button('ticket:ask', 'Open a ticket', ButtonStyle.Primary))],
});

const ticketOf = (i) => {
  const ticket = get('SELECT * FROM tickets WHERE channel = ?', i.channelId);
  if (!ticket) throw new UserError('This ticket is already closed.');
  return ticket;
};

const current = (guild, user) => {
  const ticket = get('SELECT * FROM tickets WHERE guild = ? AND user = ?', guild.id, user.id);
  if (!ticket) return null;
  if (guild.channels.cache.has(ticket.channel)) return ticket;
  run('DELETE FROM tickets WHERE channel = ?', ticket.channel); // the channel was deleted by hand
  return null;
};

async function transcript(channel) {
  const messages = [];
  for (let before; messages.length < 2000;) {
    const page = [...(await channel.messages.fetch({ limit: 100, before })).values()];
    messages.push(...page);
    if (page.length < 100) break;
    before = page.at(-1).id;
  }
  return messages.reverse().map((m) => {
    const files = m.attachments.map((file) => ` [${file.url}]`).join('');
    const text = m.content || m.embeds.map((e) => e.description).filter(Boolean).join('\n');
    return `[${m.createdAt.toISOString().slice(0, 16).replace('T', ' ')} UTC] ${m.author.username}: ${text}${files}`;
  }).join('\n');
}

export default {
  components: {
    async ticket(i, action) {
      if (action === 'ask') {
        const open = current(i.guild, i.user);
        if (open) throw new UserError(`You already have a ticket: <#${open.channel}>`);
        return i.showModal(new ModalBuilder().setCustomId('ticket:open').setTitle('Open a ticket').addLabelComponents(
          new LabelBuilder().setLabel('What do you need help with?').setTextInputComponent(
            new TextInputBuilder().setCustomId('subject').setStyle(TextInputStyle.Paragraph).setMinLength(5).setMaxLength(1000))));
      }

      if (action === 'open') {
        const key = `${i.guildId}:${i.user.id}`;
        if (opening.has(key) || current(i.guild, i.user)) throw new UserError('You already have a ticket open.');
        opening.add(key);
        try {
          await i.deferReply({ flags: 64 });
          const subject = i.fields.getTextInputValue('subject');
          const staff = i.guild.roles.cache.get(settings(i.guildId).staffRole);
          const see = [P.ViewChannel, P.SendMessages, P.ReadMessageHistory, P.AttachFiles, P.EmbedLinks];
          const channel = await i.guild.channels.create({
            name: `ticket-${i.user.username}`, type: ChannelType.GuildText, parent: channelFor(i.guild, 'tickets') ?? null,
            permissionOverwrites: [
              { id: i.guild.roles.everyone.id, deny: [P.ViewChannel] },
              { id: i.client.user.id, allow: [...see, P.ManageChannels] },
              { id: i.user.id, allow: see },
              ...(staff ? [{ id: staff.id, allow: see }] : []),
            ],
          });
          run('INSERT INTO tickets (channel, guild, user, subject, opened_at) VALUES (?, ?, ?, ?, ?)', channel.id, i.guildId, i.user.id, subject, Date.now());
          await channel.send({
            content: `${i.user}${staff ? ` ${staff}` : ''}`,
            embeds: [embed(subject).setTitle(`Ticket from ${i.user.displayName}`)],
            components: [row(button('ticket:claim', 'Claim'), button('ticket:close', 'Close', ButtonStyle.Danger))],
            allowedMentions: { users: [i.user.id], roles: staff ? [staff.id] : [] },
          });
          await i.editReply({ embeds: [embed(`Your ticket is open: ${channel}`)] });
        } finally {
          opening.delete(key);
        }
        return;
      }

      const ticket = ticketOf(i);
      if (action === 'claim') {
        if (!isStaff(i.member)) throw new UserError('Only staff can claim a ticket.');
        if (ticket.claimed_by) throw new UserError(`<@${ticket.claimed_by}> already claimed this ticket.`);
        run('UPDATE tickets SET claimed_by = ? WHERE channel = ?', i.user.id, i.channelId);
        return i.reply({ embeds: [embed(`${i.user} will help you with this.`)] });
      }

      if (!isStaff(i.member) && i.user.id !== ticket.user) throw new UserError('Only staff or the person who opened this can close it.');
      if (action === 'close') {
        return i.reply({ ...quiet('Close this ticket? The channel is deleted, and the staff keep a copy of the conversation.'), components: [row(button('ticket:confirm', 'Close ticket', ButtonStyle.Danger))] });
      }
      if (action === 'confirm') {
        await i.update({ embeds: [embed('Closing…')], components: [] });
        const text = await transcript(i.channel);
        const saved = await log(i.guild, {
          embeds: [embed(`Ticket from <@${ticket.user}>, opened ${when(ticket.opened_at)}, closed by ${i.user}${ticket.claimed_by ? `, claimed by <@${ticket.claimed_by}>` : ''}.\n>>> ${clip(ticket.subject, 500)}`)],
          files: [new AttachmentBuilder(Buffer.from(text), { name: `${i.channel.name}.txt` })],
        });
        if (!saved) throw new UserError("I couldn't save a copy, so the ticket stays open. Staff: check the log channel with `/config view`.");
        run('DELETE FROM tickets WHERE channel = ?', i.channelId);
        await i.channel.delete(`Ticket closed by ${i.user.username}`);
      }
    },
  },
};
