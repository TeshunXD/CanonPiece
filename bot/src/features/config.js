import { ChannelType, PermissionFlagsBits as P, SlashCommandBuilder } from 'discord.js';
import { settings, updateSettings } from '../db.js';
import { assertAssignable, assertSelfServe, channelFor, clip, colors, embed, quiet, UserError } from '../util.js';
import { ticketPanel } from './tickets.js';
import { verifyPanel } from './welcome.js';

const kinds = {
  log: 'Staff log', welcome: 'Welcome cards', levels: 'Level-ups', suggestions: 'Suggestions', starboard: 'Starboard',
  tickets: 'Tickets (category)', cabins: 'Voice rooms (join to create)',
};
const typeOf = (kind) => ({ tickets: ChannelType.GuildCategory, cabins: ChannelType.GuildVoice }[kind] ?? ChannelType.GuildText);
const rules = {
  spam: 'Spam (over 6 messages in 5 seconds)', invites: 'Discord invites', mentions: 'More than 5 mentions', caps: 'Mostly capital letters',
  links: 'All links', raid: 'Raid protection',
};
const starterRoles = { 5: 'Rookie', 10: 'Supernova', 20: 'Warlord', 35: 'Emperor', 50: 'Pirate King' };

const onOff = (o) => o.setName('on').setDescription('On or off').setRequired(true);
const choices = (map) => Object.entries(map).map(([value, name]) => ({ name, value }));

const actions = {
  view(i, s) {
    const role = (id) => (id ? `<@&${id}>` : 'not set');
    const levels = Object.entries(s.levelRoles).map(([level, id]) => `Level ${level}: <@&${id}>`).join('\n') || 'none';
    return i.reply({
      ...quiet(''), embeds: [embed(Object.entries(kinds).map(([k, name]) => `${name}: ${s.channels[k] ? `<#${s.channels[k]}>` : 'not set'}`).join('\n')).setTitle('Settings').addFields(
        { name: 'Roles', value: `Staff: ${role(s.staffRole)}\nMembers: ${role(s.memberRole)} (${s.verify ? 'given by the rules button' : 'given on joining'})` },
        { name: 'Level roles', value: levels },
        { name: 'XP', value: `Rate: ×${s.xpRate}\nNo XP in: ${s.noXpChannels.map((id) => `<#${id}>`).join(', ') || 'nowhere'}` },
        { name: 'Automod', value: Object.entries(rules).map(([k, name]) => `${s.automod[k] ? '🟢' : '⚫'} ${name}`).join('\n') },
        { name: 'Banned words', value: clip(s.bannedWords.map((word) => `||${word}||`).join(', ') || 'none', 1000) },
        { name: 'Stars needed for the starboard', value: String(s.starThreshold) })],
    });
  },
  channel(i) {
    const kind = i.options.getString('for'), channel = i.options.getChannel('channel');
    if (channel && channel.type !== typeOf(kind)) throw new UserError(`${kinds[kind]} needs a ${{ [ChannelType.GuildCategory]: 'category', [ChannelType.GuildVoice]: 'voice channel' }[typeOf(kind)] ?? 'text channel'}.`);
    updateSettings(i.guildId, (s) => { if (channel) s.channels[kind] = channel.id; else delete s.channels[kind]; });
    return i.reply(quiet(channel ? `${kinds[kind]}: ${channel}` : `${kinds[kind]} is off.`));
  },
  'staff-role'(i) {
    const role = i.options.getRole('role');
    updateSettings(i.guildId, (s) => { s.staffRole = role.id; });
    return i.reply(quiet(`${role} can now see new tickets and decide on suggestions.`));
  },
  'member-role'(i) {
    const role = i.options.getRole('role'), verify = i.options.getBoolean('needs-rules-button') ?? false;
    assertSelfServe(role);
    updateSettings(i.guildId, (s) => Object.assign(s, { memberRole: role.id, verify }));
    return i.reply(quiet(verify ? `Members get ${role} when they press the rules button. Post it with \`/panel\`.` : `Everyone who joins gets ${role}.`));
  },
  'level-role'(i) {
    const level = i.options.getInteger('level'), role = i.options.getRole('role');
    if (role) assertAssignable(role);
    updateSettings(i.guildId, (s) => { if (role) s.levelRoles[level] = role.id; else delete s.levelRoles[level]; });
    return i.reply(quiet(role ? `Level ${level} now gives ${role}.` : `Level ${level} no longer gives a role.`));
  },
  xp(i) {
    const rate = i.options.getNumber('rate'), channel = i.options.getChannel('toggle-channel');
    if (rate === null && !channel) throw new UserError('Choose a rate or a channel.');
    const next = updateSettings(i.guildId, (s) => {
      if (rate !== null) s.xpRate = rate;
      if (channel) s.noXpChannels = s.noXpChannels.includes(channel.id) ? s.noXpChannels.filter((id) => id !== channel.id) : [...s.noXpChannels, channel.id];
    });
    return i.reply(quiet(`XP rate: ×${next.xpRate}. No XP in: ${next.noXpChannels.map((id) => `<#${id}>`).join(', ') || 'nowhere'}.`));
  },
  automod(i) {
    const rule = i.options.getString('rule'), on = i.options.getBoolean('on');
    updateSettings(i.guildId, (s) => { s.automod[rule] = on; });
    return i.reply(quiet(`${rules[rule]}: ${on ? 'on' : 'off'}.`));
  },
  'banned-word'(i) {
    const word = i.options.getString('word').toLowerCase().trim();
    if (!word) throw new UserError('Write a word.');
    const { bannedWords } = updateSettings(i.guildId, (s) => {
      s.bannedWords = s.bannedWords.includes(word) ? s.bannedWords.filter((w) => w !== word) : [...s.bannedWords, word];
    });
    return i.reply(quiet(bannedWords.includes(word) ? `||${word}|| is now banned.` : `||${word}|| is allowed again.`));
  },
  stars(i) {
    const n = i.options.getInteger('count');
    updateSettings(i.guildId, (s) => { s.starThreshold = n; });
    return i.reply(quiet(`A message needs ${n} ⭐ to reach the starboard.`));
  },
};

/** Creates whatever is still missing. Running it again never makes a second copy or changes what is there. */
async function setup(i) {
  await i.deferReply({ flags: 64 });
  const { guild } = i, everyone = guild.roles.everyone.id, me = guild.client.user.id;
  const made = [];
  const role = async (name, options = {}) => {
    const created = await guild.roles.create({ name, permissions: [], reason: 'Bot setup', ...options });
    made.push(`${created}`);
    return created.id;
  };
  const channel = async (kind, name, options = {}) => {
    if (channelFor(guild, kind)) return;
    const created = await guild.channels.create({ name, type: typeOf(kind), reason: 'Bot setup', ...options });
    updateSettings(guild.id, (s) => { s.channels[kind] = created.id; }); // saved one by one, so a failed run can be continued
    made.push(`${created}`);
  };

  const { staffRole, levelRoles } = settings(guild.id);
  if (!guild.roles.cache.has(staffRole)) {
    const id = await role('Staff', { colors: { primaryColor: colors.red }, hoist: true });
    updateSettings(guild.id, (s) => { s.staffRole = id; });
  }
  if (!Object.keys(levelRoles).length) {
    for (const [level, name] of Object.entries(starterRoles).reverse()) { // highest first, because each new role goes to the bottom
      const id = await role(name, { hoist: true });
      updateSettings(guild.id, (s) => { s.levelRoles[level] = id; });
    }
  }
  const staff = settings(guild.id).staffRole;
  const post = [P.ViewChannel, P.SendMessages, P.EmbedLinks, P.AttachFiles, P.ReadMessageHistory];
  const botOnly = [{ id: everyone, deny: [P.SendMessages] }, { id: me, allow: post }];
  const hidden = [{ id: everyone, deny: [P.ViewChannel] }, { id: me, allow: post }, { id: staff, allow: [P.ViewChannel, P.ReadMessageHistory] }];
  await channel('log', 'staff-log', { permissionOverwrites: hidden });
  await channel('welcome', 'welcome', { permissionOverwrites: botOnly });
  await channel('levels', 'level-ups', { permissionOverwrites: botOnly });
  await channel('suggestions', 'suggestions', { permissionOverwrites: botOnly });
  await channel('starboard', 'starboard', { permissionOverwrites: botOnly });
  await channel('tickets', 'Tickets', { permissionOverwrites: hidden });
  await channel('cabins', '➕ New cabin');
  await i.editReply({
    embeds: [embed(made.length
      ? `Made ${made.join(', ')}.\n\n**Next**\n1. Give yourself and your moderators the <@&${staff}> role.\n2. Post the support button with \`/panel\`.\n3. Look through \`/config view\`.`
      : 'Everything is already set up. See `/config view`.')],
  });
}

const sub = (name, text, build = (s) => s) => (s) => build(s.setName(name).setDescription(text));
export default {
  commands: [
    {
      data: new SlashCommandBuilder().setName('setup').setDescription('Make the channels and roles the bot needs; existing ones are left alone')
        .setDefaultMemberPermissions(P.Administrator),
      run: setup,
    },
    {
      data: new SlashCommandBuilder().setName('panel').setDescription('Post the support button or the rules button in this channel')
        .setDefaultMemberPermissions(P.ManageGuild)
        .addStringOption((o) => o.setName('type').setDescription('Which one').setRequired(true)
          .addChoices({ name: 'Support tickets', value: 'tickets' }, { name: 'Agree to the rules', value: 'verify' })),
      async run(i) {
        const verify = i.options.getString('type') === 'verify';
        const { memberRole, verify: on } = settings(i.guildId);
        if (verify && !(on && i.guild.roles.cache.has(memberRole))) throw new UserError('First choose the role with `/config member-role`, with `needs-rules-button` on.');
        await i.channel.send(verify ? verifyPanel() : ticketPanel());
        await i.reply(quiet('Posted.'));
      },
    },
    {
      data: new SlashCommandBuilder().setName('config').setDescription('Change how the bot works')
        .setDefaultMemberPermissions(P.ManageGuild)
        .addSubcommand(sub('view', 'Show all settings'))
        .addSubcommand(sub('channel', 'Choose the channel for a feature; leave the channel empty to turn it off', (s) => s
          .addStringOption((o) => o.setName('for').setDescription('Feature').setRequired(true).addChoices(choices(kinds)))
          .addChannelOption((o) => o.setName('channel').setDescription('Channel').addChannelTypes(ChannelType.GuildText, ChannelType.GuildVoice, ChannelType.GuildCategory))))
        .addSubcommand(sub('staff-role', 'Choose who sees tickets and decides on suggestions', (s) => s
          .addRoleOption((o) => o.setName('role').setDescription('Role').setRequired(true))))
        .addSubcommand(sub('member-role', 'Choose the role that new members get', (s) => s
          .addRoleOption((o) => o.setName('role').setDescription('Role').setRequired(true))
          .addBooleanOption((o) => o.setName('needs-rules-button').setDescription('Give it only after they press the rules button'))))
        .addSubcommand(sub('level-role', 'Give a role at a level; leave the role empty to remove it', (s) => s
          .addIntegerOption((o) => o.setName('level').setDescription('Level').setRequired(true).setMinValue(1).setMaxValue(500))
          .addRoleOption((o) => o.setName('role').setDescription('Role'))))
        .addSubcommand(sub('xp', 'Change how fast people level, or turn XP on or off in a channel', (s) => s
          .addNumberOption((o) => o.setName('rate').setDescription('1 is normal, 2 is double').setMinValue(0).setMaxValue(10))
          .addChannelOption((o) => o.setName('toggle-channel').setDescription('Turn XP off here, or back on').addChannelTypes(ChannelType.GuildText))))
        .addSubcommand(sub('automod', 'Turn an automod rule on or off', (s) => s
          .addStringOption((o) => o.setName('rule').setDescription('Rule').setRequired(true).addChoices(choices(rules)))
          .addBooleanOption(onOff)))
        .addSubcommand(sub('banned-word', 'Ban a word or phrase, or allow it again', (s) => s
          .addStringOption((o) => o.setName('word').setDescription('Word').setRequired(true).setMaxLength(60))))
        .addSubcommand(sub('stars', 'How many ⭐ a message needs for the starboard', (s) => s
          .addIntegerOption((o) => o.setName('count').setDescription('Stars').setRequired(true).setMinValue(1).setMaxValue(100)))),
      run: (i) => actions[i.options.getSubcommand()](i, settings(i.guildId)),
    },
  ],
};
