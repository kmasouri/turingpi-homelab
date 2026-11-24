# Portainer

## About

Portainer provides a web UI for managing Docker and Docker Swarm resources. This stack also deploys the Portainer agent globally so Portainer can communicate with every Linux node in the Swarm.

## Deployment

| Field | Value |
| --- | --- |
| Runtime | Swarm |
| Compose file | `services/portainer/compose.yaml` |
| Stack name | `portainer` |
| Deploy | `sudo docker stack deploy -c services/portainer/compose.yaml portainer` |
| Update | `sudo docker stack deploy -c services/portainer/compose.yaml portainer` |
| Stop | `sudo docker stack rm portainer` |
| Access | `https://portainer.lab.local/` |
| Persistent data | Docker volume `volume`, created as `portainer_volume`, mounted at `/data` |

## Notes

- The Portainer agent runs globally, with one instance per Linux node.
- The Portainer UI is constrained to a manager node.
- NGINX proxies the UI over the shared overlay to Portainer's HTTPS port `9443`. The global Swarm agent communicates with Portainer on the stack's own overlay.
- If the image tag already exists locally and you want to force a refresh, run `sudo docker service update --force portainer_portainer`.
