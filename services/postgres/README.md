# Postgres

## About

Postgres provides a PostgreSQL database service for homelab applications that need relational storage.

## Deployment

| Field | Value |
| --- | --- |
| Runtime | Swarm |
| Compose file | `services/postgres/compose.yaml` |
| Stack name | `postgres` |
| Deploy | `sudo docker stack deploy -c services/postgres/compose.yaml postgres` |
| Update | `sudo docker stack deploy -c services/postgres/compose.yaml postgres` |
| Stop | `sudo docker stack rm postgres` |
| Access | `postgres.lab.local:5432` |
| Persistent data | Docker volume `volume`, created as `postgres_volume`, mounted at `/var/lib/postgresql/data` |

## Notes

- The NGINX stack publishes TCP port `5432` and forwards connections to Postgres over the Swarm overlay.
- Change the default `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` values before using this outside a trusted local environment.
- The service is constrained to a manager node.
- If the image tag already exists locally and you want to force a refresh, run `sudo docker service update --force postgres_postgres`.
