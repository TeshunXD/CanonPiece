import { PermissionFlagsBits, SlashCommandBuilder } from 'discord.js';
import { addBerries, all, get, member, run, spendBerries } from '../db.js';
import { assertSelfServe, berries, embed, quiet, UserError, when } from '../util.js';

const HOUR = 36e5, DAY = 24 * HOUR;
const pick = (list) => list[Math.floor(Math.random() * list.length)];
const between = (low, high) => low + Math.floor(Math.random() * (high - low + 1));

const voyages = [
  'You found a chest wedged in a coral reef and sold what was inside for',
  'You washed dishes on a floating restaurant and earned',
  'You ferried a merchant through the Calm Belt. They paid',
  'You caught a small Sea King. The cook bought it for',
  'You drew a map of an unnamed island and sold it for',
  'You won an eating contest in port. First prize was',
  'You turned in a pirate nobody had heard of for',
  'You patched up a leaking ship in Water 7 and charged',
];

export default {
  commands: [
    {
      data: new SlashCommandBuilder().setName('daily').setDescription('Collect your daily berries; a streak pays more'),
      async run(i) {
        const row = member(i.guildId, i.user.id);
        const next = row.daily_at + 20 * HOUR; // 20 hours, so the time of day can shift a little
        if (Date.now() < next) throw new UserError(`You already collected today. Come back ${when(next)}.`);
        const streak = Date.now() - row.daily_at < 2 * DAY ? row.streak + 1 : 1;
        const amount = 500 + 50 * Math.min(streak - 1, 30);
        run('UPDATE members SET daily_at = ?, streak = ?, berries = berries + ? WHERE guild = ? AND user = ?',
          Date.now(), streak, amount, i.guildId, i.user.id);
        await i.reply({ embeds: [embed(`You collected **${berries(amount)}**. Streak: **${streak} day${streak === 1 ? '' : 's'}**.`)] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('voyage').setDescription('Set sail once an hour to earn berries'),
      async run(i) {
        const next = member(i.guildId, i.user.id).voyage_at + HOUR;
        if (Date.now() < next) throw new UserError(`Your ship is still being loaded. You can sail again ${when(next)}.`);
        const amount = between(80, 260);
        run('UPDATE members SET voyage_at = ?, berries = berries + ? WHERE guild = ? AND user = ?', Date.now(), amount, i.guildId, i.user.id);
        await i.reply({ embeds: [embed(`${pick(voyages)} **${berries(amount)}**.`)] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('balance').setDescription('Show how many berries someone has')
        .addUserOption((o) => o.setName('member').setDescription('Someone else')),
      async run(i) {
        const user = i.options.getUser('member') ?? i.user;
        await i.reply({ embeds: [embed(`${user} has **${berries(member(i.guildId, user.id).berries)}**.`)] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('pay').setDescription('Give some of your berries to someone')
        .addUserOption((o) => o.setName('member').setDescription('Who').setRequired(true))
        .addIntegerOption((o) => o.setName('amount').setDescription('How many berries').setRequired(true).setMinValue(1)),
      async run(i) {
        const user = i.options.getUser('member'), amount = i.options.getInteger('amount');
        if (user.bot || user.id === i.user.id) throw new UserError('Pick another person.');
        if (!spendBerries(i.guildId, i.user.id, amount)) throw new UserError("You don't have that many berries.");
        addBerries(i.guildId, user.id, amount);
        await i.reply({ content: `${user}`, embeds: [embed(`${i.user} gave ${user} **${berries(amount)}**.`)], allowedMentions: { users: [user.id] } });
      },
    },
    {
      data: new SlashCommandBuilder().setName('shop').setDescription('See the roles you can buy with berries'),
      async run(i) {
        const items = all('SELECT * FROM shop WHERE guild = ? ORDER BY price', i.guildId).filter((x) => i.guild.roles.cache.has(x.role));
        const list = items.map((x) => `<@&${x.role}> · **${berries(x.price)}**`).join('\n');
        await i.reply({ embeds: [embed(list ? `${list}\n\nBuy one with \`/buy\`.` : 'The shop is empty.').setTitle('Shop')] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('buy').setDescription('Buy a role from the shop')
        .addRoleOption((o) => o.setName('role').setDescription('A role listed in /shop').setRequired(true)),
      async run(i) {
        const role = i.options.getRole('role');
        const item = get('SELECT * FROM shop WHERE guild = ? AND role = ?', i.guildId, role.id);
        if (!item) throw new UserError(`${role} isn't for sale. See \`/shop\`.`);
        if (i.member.roles.cache.has(role.id)) throw new UserError(`You already have ${role}.`);
        assertSelfServe(role);
        if (!spendBerries(i.guildId, i.user.id, item.price)) {
          throw new UserError(`${role} costs ${berries(item.price)} and you have ${berries(member(i.guildId, i.user.id).berries)}.`);
        }
        try {
          await i.member.roles.add(role, 'Bought in the shop');
        } catch (error) {
          addBerries(i.guildId, i.user.id, item.price);
          throw error;
        }
        await i.reply({ embeds: [embed(`${i.user} bought ${role} for **${berries(item.price)}**.`)] });
      },
    },
    {
      data: new SlashCommandBuilder().setName('shop-admin').setDescription('Change what the shop sells')
        .setDefaultMemberPermissions(PermissionFlagsBits.ManageGuild)
        .addSubcommand((s) => s.setName('add').setDescription('Sell a role, or change its price')
          .addRoleOption((o) => o.setName('role').setDescription('The role').setRequired(true))
          .addIntegerOption((o) => o.setName('price').setDescription('Price in berries').setRequired(true).setMinValue(1).setMaxValue(1e9)))
        .addSubcommand((s) => s.setName('remove').setDescription('Stop selling a role')
          .addRoleOption((o) => o.setName('role').setDescription('The role').setRequired(true))),
      async run(i) {
        const role = i.options.getRole('role');
        if (i.options.getSubcommand() === 'remove') {
          const { changes } = run('DELETE FROM shop WHERE guild = ? AND role = ?', i.guildId, role.id);
          return i.reply(quiet(changes ? `${role} is no longer for sale.` : `${role} wasn't for sale.`));
        }
        assertSelfServe(role);
        const price = i.options.getInteger('price');
        run('INSERT INTO shop VALUES (?, ?, ?) ON CONFLICT (guild, role) DO UPDATE SET price = excluded.price', i.guildId, role.id, price);
        await i.reply(quiet(`${role} is for sale at ${berries(price)}.`));
      },
    },
  ],
};
