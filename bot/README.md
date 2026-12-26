# CanonPiece Discord bot

One bot for the whole server, with nothing behind a paywall. Node 22, discord.js 14 and one SQLite file.

## What it does

| Feature | Commands |
|---|---|
| Levels from chat and voice, shown as a wanted poster with your bounty; roles at levels | `/bounty` `/leaderboard` `/xp` |
| Berries (server money) and a role shop | `/daily` `/voyage` `/balance` `/pay` `/shop` `/buy` `/shop-admin` |
| One Piece trivia for berries | `/trivia` |
| Moderation with a history for each member | `/warn` `/timeout` `/untimeout` `/kick` `/ban` `/unban` `/history` `/delete-case` `/purge` `/slowmode` `/lock` `/unlock` |
| Automod: spam, invites, links, mentions, capitals, banned words, raids | `/config automod` `/config banned-word` |
| Private support tickets, with a copy saved for staff | `/panel` |
| Welcome cards, and a role on joining or after agreeing to the rules | `/config member-role` `/panel` |
| Buttons for picking roles | `/role-panel` |
| Giveaways | `/giveaway` |
| Suggestions with votes | `/suggest` |
| Starboard, private voice rooms, staff log | `/cabin`, the rest is automatic |
| Announcements now or later, saved answers, reminders, away messages | `/announce` `/tag` `/tag-admin` `/remind` `/afk` |

`/help` lists what you can use. `/config view` shows every setting.

## Set up

1. In the [Discord Developer Portal](https://discord.com/developers/applications), make a **New Application**.
2. On its **Bot** page, turn on **Server Members Intent** and **Message Content Intent**. Press **Reset Token** and copy the token.
   Anyone with the token controls the bot: never post it, and never commit it.
3. Start the bot with that token (below). It prints a link; open it and add the bot to your server.
4. In Server Settings → Roles, drag the bot's role above every role it should hand out or moderate.
5. In your server, run `/setup`. It makes the missing channels and roles, and leaves existing ones alone.

### On your computer
Needs Node 22.13 or newer.

    cd bot
    npm install
    cp .env.example .env      # then paste the token into .env
    npm start

The bot is online only while this runs.

### All day, on a host
It has to run all the time, so Cloudflare Pages, which hosts the site, can't run it. Any host that runs a Dockerfile works. On
[Railway](https://railway.com): new project from this GitHub repository, set the service's **Root Directory** to `bot`, add the variable
`DISCORD_TOKEN`, and attach a **volume** at `/data`. Without the volume, all levels and settings are lost at each deploy.
Run only one copy of the bot at a time.

## Code

- `src/bot.js` connects everything · `src/features/` has one file per feature · `src/db.js` has the saved data and default settings
- `src/cards.js` draws the poster and the welcome card
- A feature exports any of `commands`, `components` (buttons and forms, by the first part of their id), `on` (Discord events), `everyTick` and `everyMinute`
- `npm test` runs every feature against a simulated Discord (`test/fake.js`), with no token needed
