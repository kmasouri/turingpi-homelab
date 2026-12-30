# Playit.gg

Playit publishes game ports through an outbound tunnel. Run one Compose agent per node that hosts games. Each game gets its own tunnel in the playit dashboard.

## Deployment

Run these steps from the homelab repo on the game server's node. On this cluster the agent runs on `computer-1`.

1. In the [playit Docker wizard](https://playit.gg/account/setup/wizard/new-account/docker/docker-name), name the agent after the node's `hostname -s`. When moving an existing agent, reuse its key to keep its tunnels and public addresses.
2. Save only the key value in `services/playit/secret.key`. Keep the file private. Git ignores it.
3. Start the agent and check for `playit connected` in the logs.

```sh
chmod 600 services/playit/secret.key
docker compose -f services/playit/compose.yaml up -d
docker compose -f services/playit/compose.yaml logs --tail=20
```

Use `127.0.0.1` as the local IP in the tunnel dashboard. The agent uses the host network, so the game must publish its ports on the same node. For tunnel types and game-specific UDP settings, see the [ARM64 Game Servers guide](https://github.com/kmasouri/arm64-game-servers#optional-playitgg-tunnel).

To stop the agent, run `docker compose -f services/playit/compose.yaml down`. The games remain available on the LAN. To load a replacement key, run `docker compose -f services/playit/compose.yaml up -d --force-recreate`.
