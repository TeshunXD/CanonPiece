// Suggestions, starboard, tags, reminders, away messages and announcements.
import {
  ActionRowBuilder, ButtonBuilder, ButtonStyle, ChannelType, EmbedBuilder, Events, LabelBuilder, ModalBuilder,
  PermissionFlagsBits as P, SlashCommandBuilder, TextInputBuilder, TextInputStyle,
} from 'discord.js';
import { all, get, run, settings } from '../db.js';
import { channelFor, clip, colors, duration, embed, isStaff, quiet, UserError, when } from '../util.js';

// ---- Suggestions ----
function suggestionView(s) {
  const n = (vote) => get('SELECT COUNT(*) AS n FROM votes WHERE message = ? AND vote = ?', s.message, vote).n;
  const open = s.status === 'open';
  const button = (id, label, style) => new ButtonBuilder().setCustomId(id).setLabel(label).setStyle(style).setDisabled(!open);
  const status = open ? '' : `\n\n**${s.status === 'approved' ? 'Approved' : 'Declined'}** by <@${s.decided_by}>`;
  return {
    embeds: [embed(`${s.text}${status}`, open ? colors.straw : s.status === 'approved' ? colors.green : colors.red)
      .setTitle('Suggestion').addFields({ name: 'From', value: `<@${s.user}>` })],
    components: [new ActionRowBuilder().addComponents(
      button('suggest:up', `For (${n(1)})`, ButtonStyle.Success), button('suggest:down', `Against (${n(-1)})`, ButtonStyle.Danger),
      button('suggest:approved', 'Staff: approve', ButtonStyle.Secondary), button('suggest:declined', 'Staff: decline', ButtonStyle.Secondary))],
  };
}

// ---- Starboard ----
const starring = new Set(); // messages being updated right now, so that two quick stars can't post twice
async function star(reaction) {
  if (reaction.emoji.name !== '⭐') return;
  if (reaction.message.partial) await reaction.message.fetch();
  const { message } = reaction;
  if (!message.guild) return;
  const board = channelFor(message.guild, 'starboard');
  if (!board || message.channelId === board.id || starring.has(message.id)) return;
  const { everyone } = message.guild.roles;
  if (!message.channel.permissionsFor(everyone).has(P.ViewChannel) && board.permissionsFor(everyone).has(P.ViewChannel)) return; // keep private channels private
  starring.add(message.id);
  try {
    const users = await message.reactions.resolve('⭐')?.users.fetch();
    const count = users?.filter((user) => !user.bot && user.id !== message.author.id).size ?? 0;
    const saved = get('SELECT * FROM stars WHERE source = ?', message.id);
    const content = `⭐ **${count}** · ${message.url}`;
    if (saved) {
      const post = await board.messages.fetch(saved.post).catch(() => null);
      return void await post?.edit({ content });
    }
    if (count < settings(message.guildId).starThreshold) return;
    const image = message.attachments.find((file) => file.contentType?.startsWith('image/'));
    const card = embed(clip(message.content, 3000)).setTimestamp(message.createdAt)
      .setAuthor({ name: message.member?.displayName ?? message.author.displayName, iconURL: message.author.displayAvatarURL() });
    if (image) card.setImage(image.url);
    if (!message.content && !image) card.setDescription('(no text)');
    const post = await board.send({ content, embeds: [card] });
    run('INSERT INTO stars VALUES (?, ?, ?)', message.id, message.guildId, post.id);
  } finally {
    starring.delete(message.id);
  }
}

// ---- Announcements ----
const announcement = (a) => ({
  content: a.role ? `<@&${a.role}>` : undefined,
  embeds: [new EmbedBuilder().setColor(colors.red).setTitle(a.title).setDescription(a.body).setImage(a.image || null)],
  allowedMentions: { roles: a.role ? [a.role] : [] },
});

const tagName = (o) => o.setName('name').setDescription('Name of the tag').setRequired(true).setMaxLength(50);
const field = (id, label, input, description) => {
  const built = new LabelBuilder().setLabel(label).setTextInputComponent(input.setCustomId(id));
  return description ? built.setDescription(description) : built;
};

export default {
  commands: [
    {
      data: new SlashCommandBuilder().setName('suggest').setDescription('Suggest something for the server')
        .addStringOption((o) => o.setName('idea').setDescription('Your idea').setRequired(true).setMaxLength(1500)),
      async run(i) {
        const channel = channelFor(i.guild, 'suggestions');
        if (!channel) throw new UserError('Suggestions are not set up yet.');
        await i.deferReply({ flags: 64 });
        const s = { message: '', user: i.user.id, text: i.options.getString('idea'), status: 'open' };
        const message = await channel.send(suggestionView(s));
        run('INSERT INTO suggestions (message, guild, user, text) VALUES (?, ?, ?, ?)', message.id, i.guildId, s.user, s.text);
        await i.editReply({ embeds: [embed(`Your suggestion is posted: ${message.url}`)] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('tag').setDescription('Show a saved answer')
        .addStringOption((o) => tagName(o).setAutocomplete(true)),
      async autocomplete(i) {
        const typed = i.options.getFocused().toLowerCase();
        const names = all('SELECT name FROM tags WHERE guild = ? ORDER BY uses DESC', i.guildId).map((t) => t.name);
        await i.respond(names.filter((name) => name.includes(typed)).slice(0, 25).map((name) => ({ name, value: name })));
      },
      async run(i) {
        const name = i.options.getString('name').toLowerCase();
        const tag = get('SELECT * FROM tags WHERE guild = ? AND name = ?', i.guildId, name);
        if (!tag) throw new UserError(`There is no tag called "${name}".`);
        run('UPDATE tags SET uses = uses + 1 WHERE guild = ? AND name = ?', i.guildId, name);
        await i.reply(tag.text);
      },
    },
    {
      data: new SlashCommandBuilder().setName('tag-admin').setDescription('Change the saved answers')
        .setDefaultMemberPermissions(P.ManageMessages)
        .addSubcommand((s) => s.setName('save').setDescription('Add a tag, or replace one').addStringOption(tagName)
          .addStringOption((o) => o.setName('text').setDescription('What the bot says. Write \\n for a new line').setRequired(true).setMaxLength(1900)))
        .addSubcommand((s) => s.setName('delete').setDescription('Delete a tag').addStringOption(tagName)),
      async run(i) {
        const name = i.options.getString('name').toLowerCase().trim();
        if (i.options.getSubcommand() === 'delete') {
          const { changes } = run('DELETE FROM tags WHERE guild = ? AND name = ?', i.guildId, name);
          if (!changes) throw new UserError(`There is no tag called "${name}".`);
          return i.reply(quiet(`Deleted "${name}".`));
        }
        run('INSERT INTO tags (guild, name, text) VALUES (?, ?, ?) ON CONFLICT (guild, name) DO UPDATE SET text = excluded.text',
          i.guildId, name, i.options.getString('text').replaceAll('\\n', '\n'));
        await i.reply(quiet(`Saved. Use it with \`/tag ${name}\`.`));
      },
    },
    {
      data: new SlashCommandBuilder().setName('remind').setDescription('Get a reminder later')
        .addStringOption((o) => o.setName('in').setDescription('For example 30m, 2h or 1d').setRequired(true))
        .addStringOption((o) => o.setName('about').setDescription('What to remind you about').setRequired(true).setMaxLength(1000)),
      async run(i) {
        const at = Date.now() + duration(i.options.getString('in'));
        if (get('SELECT COUNT(*) AS n FROM reminders WHERE user = ?', i.user.id).n >= 25) throw new UserError('You already have 25 reminders waiting.');
        run('INSERT INTO reminders (user, channel, text, at) VALUES (?, ?, ?, ?)', i.user.id, i.channelId, i.options.getString('about'), at);
        await i.reply(quiet(`I'll remind you ${when(at)}.`));
      },
    },
    {
      data: new SlashCommandBuilder().setName('afk').setDescription('Tell people who mention you that you are away')
        .addStringOption((o) => o.setName('reason').setDescription('Why').setMaxLength(200)),
      async run(i) {
        run('INSERT OR REPLACE INTO afk VALUES (?, ?, ?, ?)', i.guildId, i.user.id, i.options.getString('reason') ?? 'Away', Date.now());
        await i.reply(quiet('You are marked as away until you next send a message.'));
      },
    },
    {
      data: new SlashCommandBuilder().setName('announce').setDescription('Write an announcement, and send it now or later')
        .setDefaultMemberPermissions(P.ManageGuild)
        .addChannelOption((o) => o.setName('channel').setDescription('Where').setRequired(true).addChannelTypes(ChannelType.GuildText, ChannelType.GuildAnnouncement))
        .addRoleOption((o) => o.setName('ping').setDescription('Role to ping'))
        .addStringOption((o) => o.setName('in').setDescription('Send it after this long, for example 2h')),
      async run(i) {
        const delay = i.options.getString('in');
        const id = ['announce', i.options.getChannel('channel').id, i.options.getRole('ping')?.id ?? '', delay ? duration(delay) : 0].join(':');
        const text = (style) => new TextInputBuilder().setStyle(style);
        await i.showModal(new ModalBuilder().setCustomId(id).setTitle('New announcement').addLabelComponents(
          field('title', 'Title', text(TextInputStyle.Short).setMaxLength(200)),
          field('body', 'Text', text(TextInputStyle.Paragraph).setMaxLength(3900)),
          field('image', 'Image link', text(TextInputStyle.Short).setRequired(false), 'Optional. Starts with https://')));
      },
    },
  ],
  components: {
    async suggest(i, action) {
      const s = get('SELECT * FROM suggestions WHERE message = ?', i.message.id);
      if (!s || s.status !== 'open') throw new UserError('This suggestion is closed.');
      if (action === 'up' || action === 'down') {
        const vote = action === 'up' ? 1 : -1;
        const same = run('DELETE FROM votes WHERE message = ? AND user = ? AND vote = ?', s.message, i.user.id, vote).changes; // pressing again takes the vote back
        if (!same) run('INSERT OR REPLACE INTO votes VALUES (?, ?, ?)', s.message, i.user.id, vote);
      } else {
        if (!isStaff(i.member)) throw new UserError('Only staff can do that.');
        run('UPDATE suggestions SET status = ?, decided_by = ? WHERE message = ?', action, i.user.id, s.message);
        Object.assign(s, { status: action, decided_by: i.user.id });
      }
      await i.update(suggestionView(s));
    },
    async announce(i, channelId, role, delay) {
      const image = i.fields.getTextInputValue('image').trim();
      if (image && !/^https:\/\/\S+$/.test(image)) throw new UserError('The image link must start with https://');
      const a = { title: i.fields.getTextInputValue('title'), body: i.fields.getTextInputValue('body'), image, role: role || null };
      if (Number(delay)) {
        const at = Date.now() + Number(delay);
        run('INSERT INTO announcements (guild, channel, author, title, body, image, role, at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
          i.guildId, channelId, i.user.id, a.title, a.body, a.image, a.role, at);
        return i.reply(quiet(`It will be posted in <#${channelId}> ${when(at)}.`));
      }
      const channel = i.guild.channels.cache.get(channelId);
      if (!channel) throw new UserError('That channel was deleted.');
      const message = await channel.send(announcement(a));
      await i.reply(quiet(`Posted: ${message.url}`));
    },
  },
  on: {
    [Events.MessageReactionAdd]: star,
    [Events.MessageReactionRemove]: star,
    async [Events.MessageCreate](message) {
      const own = get('SELECT * FROM afk WHERE guild = ? AND user = ?', message.guildId, message.author.id);
      if (own) {
        run('DELETE FROM afk WHERE guild = ? AND user = ?', message.guildId, message.author.id);
        await message.reply({ embeds: [embed(`Welcome back. You were away since ${when(own.at)}.`)] });
      }
      const away = message.mentions.users.map((user) => get('SELECT * FROM afk WHERE guild = ? AND user = ?', message.guildId, user.id)).filter(Boolean);
      if (away.length) await message.reply({ embeds: [embed(away.slice(0, 5).map((a) => `<@${a.user}> is away (${when(a.at)}): ${a.text}`).join('\n'))] });
    },
  },
  async everyTick(client) {
    for (const r of all('SELECT * FROM reminders WHERE at <= ?', Date.now())) {
      run('DELETE FROM reminders WHERE id = ?', r.id);
      const payload = { content: `<@${r.user}>`, embeds: [embed(r.text).setTitle('Reminder')], allowedMentions: { users: [r.user] } };
      try {
        await (await client.users.fetch(r.user)).send(payload);
      } catch { // DMs are closed: use the channel instead
        await client.channels.cache.get(r.channel)?.send(payload).catch((error) => console.error('Reminder:', error.message));
      }
    }
    for (const a of all('SELECT * FROM announcements WHERE at <= ?', Date.now())) {
      run('DELETE FROM announcements WHERE id = ?', a.id);
      const channel = client.channels.cache.get(a.channel);
      await channel?.send(announcement(a)).catch((error) => console.error('Announcement:', error.message));
    }
  },
};
