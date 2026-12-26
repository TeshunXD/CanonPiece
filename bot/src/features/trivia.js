import { ActionRowBuilder, ButtonBuilder, ButtonStyle, SlashCommandBuilder } from 'discord.js';
import { addBerries } from '../db.js';
import { berries, embed, quiet, UserError } from '../util.js';

const PRIZE = 100, SECONDS = 20, COOLDOWN = 60_000;

// The first answer is the right one; the order is shuffled when a question is asked. Kept to early arcs to avoid spoilers.
export const questions = [
  ['Who gave Luffy his straw hat?', 'Shanks', 'Garp', 'Gol D. Roger', 'Makino'],
  ['Which Devil Fruit did Luffy eat as a child?', 'Gum-Gum Fruit', 'Chop-Chop Fruit', 'Smoke-Smoke Fruit', 'Slip-Slip Fruit'],
  ['How many swords does Zoro fight with in his own style?', 'Three', 'One', 'Two', 'Four'],
  ['What is the name of Zoro\'s white-handled sword?', 'Wado Ichimonji', 'Sandai Kitetsu', 'Yubashiri', 'Shusui'],
  ['Where was Zoro tied up when Luffy met him?', 'Shells Town', 'Orange Town', 'Loguetown', 'Syrup Village'],
  ['Which Marine captain ruled Shells Town?', 'Morgan', 'Smoker', 'Nezumi', 'Tashigi'],
  ['Whose ship was Koby stuck on before he met Luffy?', 'Alvida', 'Buggy', 'Kuro', 'Arlong'],
  ['What can Buggy do because of his Devil Fruit?', 'Split his body into pieces', 'Turn into smoke', 'Stretch like rubber', 'Turn invisible'],
  ['What was the dog guarding in Orange Town?', 'A pet food shop', 'A bakery', 'The town hall', 'A treasure chest'],
  ['What did Kuro pretend to be in Syrup Village?', 'A butler', 'A doctor', 'A Marine', 'A cook'],
  ['Who gave the Straw Hats the Going Merry?', 'Kaya', 'Usopp', 'Zeff', 'Nojiko'],
  ['What is the name of Usopp\'s father?', 'Yasopp', 'Lucky Roux', 'Benn Beckman', 'Zeff'],
  ['What is the name of the floating restaurant where Sanji cooked?', 'Baratie', 'Going Merry', 'Spiders Cafe', 'Arlong Park'],
  ['Which body part does Sanji refuse to fight with?', 'His hands', 'His legs', 'His head', 'His elbows'],
  ['Who defeated Zoro at the Baratie?', 'Mihawk', 'Don Krieg', 'Gin', 'Arlong'],
  ['What kind of fish-man is Arlong?', 'Sawshark', 'Octopus', 'Manta ray', 'Whale shark'],
  ['What fruit grew in the groves of Nami\'s home?', 'Tangerines', 'Apples', 'Lemons', 'Peaches'],
  ['What is the name of Nami\'s adoptive mother?', 'Bell-mère', 'Nojiko', 'Makino', 'Kuina'],
  ['In which town was Gol D. Roger executed?', 'Loguetown', 'Orange Town', 'Cocoyasi Village', 'Foosha Village'],
  ['What is the name of the whale at Reverse Mountain?', 'Laboon', 'Merry', 'Surume', 'Momoo'],
  ['What kind of animal is Chopper?', 'Reindeer', 'Raccoon', 'Bear', 'Moose'],
  ['Which doctor first took Chopper in?', 'Hiriluk', 'Kureha', 'Crocus', 'Hogback'],
  ['Which kingdom is Vivi the princess of?', 'Alabasta', 'Drum', 'Dressrosa', 'Goa'],
  ['What is Sanji\'s dream?', 'To find the All Blue', 'To open a restaurant', 'To become Pirate King', 'To cook for a king'],
  ['What does Luffy want to become?', 'King of the Pirates', 'An admiral', 'The greatest swordsman', 'A Warlord'],
];

const games = new Map();   // message id → { right, tried, timer, … }
const started = new Map(); // user id → when they last started a game

export default {
  commands: [{
    data: new SlashCommandBuilder().setName('trivia').setDescription(`One Piece question: the first right answer wins ${PRIZE} berries`),
    async run(i) {
      if (Date.now() - (started.get(i.user.id) ?? 0) < COOLDOWN) throw new UserError('You can start one question a minute.');
      started.set(i.user.id, Date.now());
      const [question, right, ...wrong] = questions[Math.floor(Math.random() * questions.length)];
      const answers = [right, ...wrong].map((text) => [Math.random(), text]).sort((a, b) => a[0] - b[0]).map(([, text]) => text);
      const buttons = (done) => [new ActionRowBuilder().addComponents(answers.map((text, k) => new ButtonBuilder()
        .setCustomId(`trivia:${k}`).setLabel(text).setDisabled(done).setStyle(done && text === right ? ButtonStyle.Success : ButtonStyle.Secondary)))];
      const card = (text) => [embed(`**${question}**\n\n${text}`)];
      const reply = await i.reply({ embeds: card(`First right answer wins ${berries(PRIZE)}. You get one try.`), components: buttons(false), withResponse: true });
      const { id } = reply.resource.message;
      const timer = setTimeout(() => {
        games.delete(id);
        i.editReply({ embeds: card(`Time is up. The answer was **${right}**.`), components: buttons(true) }).catch(() => null);
      }, SECONDS * 1000);
      timer.unref();
      games.set(id, { right: answers.indexOf(right), tried: new Set(), timer, card, buttons });
    },
  }],
  components: {
    async trivia(i, choice) {
      const game = games.get(i.message.id);
      if (!game) throw new UserError('This question is over.');
      if (game.tried.has(i.user.id)) throw new UserError('You already had your try.');
      game.tried.add(i.user.id);
      if (Number(choice) !== game.right) return i.reply(quiet('Not that one.'));
      games.delete(i.message.id);
      clearTimeout(game.timer);
      addBerries(i.guildId, i.user.id, PRIZE);
      await i.update({ embeds: game.card(`${i.user} got it and wins **${berries(PRIZE)}**.`), components: game.buttons(true) });
    },
  },
  everyMinute() {
    for (const [user, at] of started) if (Date.now() - at > COOLDOWN) started.delete(user);
  },
};
