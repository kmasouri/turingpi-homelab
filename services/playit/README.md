# Playit.gg

Swarm runs one Playit agent on each node labeled `playit=true`. Each agent can serve several games on its node. The dashboard manages one tunnel per game.

## Add a game node

1. In the [Playit Docker wizard](https://playit.gg/account/setup/wizard/new-account/docker/docker-name), name the agent after the node's hostname. When moving an existing agent into Swarm, reuse its key to keep its tunnels and public addresses.
2. On that node, create `/var/lib/playit` and save only the key value to `/var/lib/playit/secret.key`. Make the file readable only by root. Swarm mounts each node's own file read-only.
3. From a Swarm manager, label the node after its key is in place.

```sh
docker node update --label-add playit=true computer-1
```

## Deploy and check the agent

Run from the homelab repo on a Swarm manager. When migrating a Compose agent, stop the old container before deploying the stack so the key has one active agent.

```sh
docker stack deploy -c services/playit/compose.yaml playit
docker service ps playit_agent
docker service logs --tail 20 playit_agent
```

In the Playit dashboard, select the agent on the same node as the game and use `127.0.0.1` as the local IP. The agent uses the host network and reaches game ports published on that node. See the [ARM64 Game Servers guide](https://github.com/kmasouri/arm64-game-servers#optional-playitgg-tunnel) for game-specific UDP settings.

Use `docker node update --label-rm playit <node-name>` to stop the agent on one node or `docker stack rm playit` to stop every agent in this cluster. To replace one node's key, remove its label, wait for its task to stop, replace the file, then add the label again.
