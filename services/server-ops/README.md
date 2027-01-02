# Server Ops

Operators use `/serverops health` and `/serverops restart` in a designated Discord channel and pick a service from the list. Server Ops connects to the Docker socket on the host where it runs. Swarm runs one replica on `computer-1`, where it can manage the configured Docker containers.

## Configure Discord

1. Create a dedicated Discord application and bot. Install it to your Discord server with the `bot` and `applications.commands` scopes.
2. Enable Developer Mode in Discord and copy the server, channel, and operator role IDs into `config/bot.json`. Assign the operator role to the people who can use these commands.
3. Give the bot **View Channel** if the channel is private and **Send Messages** if you want it to reply to mentions. Save the bot token as `config/bot-token` in the ignored config directory.

## Deploy on computer-1

From `services/server-ops`, create the local config and edit it to match your Discord IDs and container names.

```sh
umask 077
mkdir -p config
cp -n bot.example.json config/bot.json
```

After saving the token and config, create the Swarm secret once:

```sh
docker secret create server_ops_discord_token config/bot-token
```

Build and deploy the bot from the repository root on `computer-1`:

```sh
docker build -t server-ops-bot:local services/server-ops
docker stack deploy --resolve-image never -c services/server-ops/compose.yaml server-ops
docker service ps server-ops_bot
```

The image is built locally on the node that runs the bot. The Compose file uses group ID 983, the Docker socket group on `computer-1`. To deploy an updated local image with the same tag, rebuild it and run `docker service update --force server-ops_bot`.

The socket grants the bot full Docker access on this host. The bot only accepts commands from the configured Discord role and channel and only looks up containers listed in its config.

Mention the bot in the configured channel to get clickable command links. Use `/serverops health` and pick a service to check its Docker container state without restarting it. Command replies are visible to everyone who can read the channel. Permission denials are private. A running container can still be starting up. Use `/serverops restart` when you're ready to restart a service. Each service has a five-minute restart cooldown.

To add another service, add its ID, display label, and exact Docker container name under `servers` in `config/bot.json`, then change the config key in both the service’s `source` and the top-level `configs` section (for example, from `bot_config_v1` to `bot_config_v2`). Redeploy the stack to apply it. Swarm configs are immutable.
