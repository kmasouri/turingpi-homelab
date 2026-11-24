# NGINX

NGINX routes web requests by hostname using `services/nginx/nginx.conf`. It also forwards PostgreSQL TCP connections on port `5432`. Pi-hole handles DNS directly on port `53` so its query log records LAN client addresses.

See the [homelab network diagram](../../README.md#network-diagram) for the traffic paths.

## Deployment

Create the shared overlay before deploying Portal and Portainer. The proxy also joins the networks created by the `monitoring` and `postgres` stacks.

```sh
docker network create --driver overlay --attachable homelab-proxy
```

Create the `homelab_tls_certificate` and `homelab_tls_key` Swarm secrets from PEM files with certificate names `lab.local` and `*.lab.local`. Create the secrets before deploying monitoring, which uses the public certificate for HTTPS probes.

```sh
docker secret create homelab_tls_certificate /path/to/certificate.pem
docker secret create homelab_tls_key /path/to/private-key.pem
```

Deploy NGINX after the monitoring and Postgres stacks have created their overlays.

```sh
docker stack deploy -c services/nginx/compose.yaml nginx
```

Create Pi-hole CNAMEs to `lab.local` for `portal.lab.local`, `portainer.lab.local`, `grafana.lab.local`, `prometheus.lab.local`, `blackbox.lab.local`, `node-exporter.lab.local`, `pihole.lab.local`, and `postgres.lab.local`.

Run `docker service update --force nginx_nginx` after editing `services/nginx/nginx.conf`. The homelab certificate is self-signed, so clients need to trust it for browser warnings to clear.
