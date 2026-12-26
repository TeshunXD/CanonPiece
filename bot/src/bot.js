import { Client, Events, GatewayIntentBits as I, Options, Partials, PermissionFlagsBits as P, PermissionsBitField } from 'discord.js';
import automod from './features/automod.js';
import cabins from './features/cabins.js';
import community from './features/community.js';
import config from './features/config.js';
import economy from './features/economy.js';
import giveaways from './features/giveaways.js';
import info from './features/info.js';
import levels from './features/levels.js';
import logs from './features/logs.js';
import moderation from './features/moderation.js';
import roles from './features/roles.js';
import tickets from './features/tickets.js';
import trivia from './features/trivia.js';
import welcome from './features/welcome.js';
import { commands } from './registry.js';
import { colors, quiet, UserError } from './util.js';

// Order matters: a feature that returns 'stop' for an event ends it there, so automod goes first.
// logs sees edits before automod can delete them.
const features = [logs, automod, levels, community, welcome, cabins, tickets, giveaways, roles, trivia, economy, moderation, config, info];
const components = new Map();
for (const feature of features) {
  for (const command of feature.commands ?? []) commands.set(command.data.name, { ...command, data: command.data.toJSON() });
  for (const [name, handler] of Object.entries(feature.components ?? {})) components.set(name, handler);
}

/** What the bot asks for when it is added to a server. It does not need Administrator. */
export const permissions = new PermissionsBitField([
  P.ViewChannel, P.SendMessages, P.SendMessagesInThreads, P.EmbedLinks, P.AttachFiles, P.ReadMessageHistory, P.AddReactions, P.MentionEveryone,
  P.ManageMessages, P.ManageChannels, P.ManageRoles, P.KickMembers, P.BanMembers, P.ModerateMembers, P.Connect, P.MoveMembers,
]);

const problems = {
  50013: "Discord didn't let me do that. My role may be missing a permission, or it is too low in Server Settings → Roles.",
  50001: "I can't see that channel. Give my role access to it.",
};

async function answer(i, run) {
  try {
    await run();
  } catch (error) {
    if (!(error instanceof UserError)) console.error(`Failed: ${i.commandName ?? i.customId}`, error);
    const text = error instanceof UserError ? error.message : problems[error.code] ?? 'Something went wrong. Please try again.';
    const payload = quiet(text, colors.red);
    await (i.deferred && !i.replied ? i.editReply({ embeds: payload.embeds }) : i.replied || i.deferred ? i.followUp(payload) : i.reply(payload))
      .catch((failure) => console.error('Could not show an error:', failure.message));
  }
}

export function createBot(options = {}) {
  const client = new Client({
    intents: [I.Guilds, I.GuildMembers, I.GuildModeration, I.GuildMessages, I.GuildMessageReactions, I.GuildVoiceStates, I.MessageContent],
    partials: [Partials.Message, Partials.Reaction, Partials.User, Partials.GuildMember],
    allowedMentions: { parse: [] }, // nothing pings unless a message says so
    sweepers: { ...Options.DefaultSweeperSettings, messages: { interval: 3600, lifetime: 24 * 3600 } },
    ...options,
  });

  const names = new Set(features.flatMap((feature) => Object.keys(feature.on ?? {})));
  for (const name of names) {
    client.on(name, async (...args) => {
      if (name === Events.MessageCreate) {
        const [message] = args;
        if (!message.guild || !message.member || message.author.bot || message.system) return;
      }
      for (const feature of features) {
        try {
          if (await feature.on?.[name]?.(...args) === 'stop') break;
        } catch (error) {
          console.error(`Failed: ${name}`, error); // one broken feature must not stop the others
        }
      }
    });
  }

  client.on(Events.InteractionCreate, (i) => {
    if (!i.inCachedGuild()) return;
    if (i.isAutocomplete()) return commands.get(i.commandName)?.autocomplete?.(i).catch((error) => console.error('Autocomplete:', error.message));
    if (i.isChatInputCommand()) return answer(i, () => commands.get(i.commandName).run(i));
    if (i.isButton() || i.isModalSubmit()) {
      const [name, ...args] = i.customId.split(':');
      const handler = components.get(name);
      if (handler) return answer(i, () => handler(i, ...args));
    }
  });

  const register = (guild) => guild.commands.set([...commands.values()].map(({ data }) => data))
    .catch((error) => console.error(`Could not add commands to ${guild.name}:`, error.message));
  client.on(Events.GuildCreate, register);
  client.once(Events.ClientReady, async () => {
    console.log(`Signed in as ${client.user.tag}`);
    console.log(`Add the bot to a server: ${client.generateInvite({ scopes: ['bot', 'applications.commands'], permissions })}`);
    await Promise.all(client.guilds.cache.map(register));
    repeat('everyTick', 10_000);
    repeat('everyMinute', 60_000);
  });
  client.on(Events.Error, (error) => console.error('Connection:', error.message));

  /** Runs a job on every feature, and never starts a round before the last one has ended. */
  async function tick(job) {
    for (const feature of features) {
      try {
        await feature[job]?.(client);
      } catch (error) {
        console.error(`Failed: ${job}`, error);
      }
    }
  }
  function repeat(job, ms) {
    let busy = false;
    setInterval(async () => {
      if (busy) return;
      busy = true;
      await tick(job);
      busy = false;
    }, ms).unref();
  }

  return Object.assign(client, { tick });
}
