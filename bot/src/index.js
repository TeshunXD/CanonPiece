import { createBot } from './bot.js';

if (!process.env.DISCORD_TOKEN) {
  console.error('DISCORD_TOKEN is missing. Copy .env.example to .env and paste your bot token there.');
  process.exit(1);
}
const client = createBot();
for (const signal of ['SIGINT', 'SIGTERM']) process.once(signal, () => client.destroy().finally(() => process.exit(0)));

client.login().catch((error) => {
  console.error(/disallowed intents/i.test(error.message)
    ? 'Turn on "Server Members Intent" and "Message Content Intent" in the Discord Developer Portal, under Bot.'
    : `Could not sign in: ${error.message}`);
  process.exit(1);
});
