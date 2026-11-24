<!-- markdownlint-disable MD024 -->

# 🐋 turingpi-homelab

Docker Compose and Docker Swarm configuration for running homelab services on a Turing Pi cluster.

## Network diagram

```mermaid
flowchart LR
    lan["LAN clients"]
    subgraph rk["computer-1 · 192.168.68.101"]
        dns["Pi-hole DNS"]
        nginx["NGINX"]
        web["Portal and Portainer"]
        monitoring["Grafana, Prometheus, and exporters"]
        admin["Pi-hole admin"]
        postgres["PostgreSQL"]
    end
    lan -->|"DNS · TCP/UDP 53"| dns
    lan -->|"Web · TCP 80/443"| nginx
    lan -->|"PostgreSQL · TCP 5432"| nginx
    nginx -->|"Hostname · Swarm overlay"| web
    nginx -->|"Hostname · Swarm overlay"| monitoring
    nginx -->|"pihole.lab.local · 172.18.0.1:8080"| admin
    nginx -->|"TCP 5432 · Swarm overlay"| postgres
```

Pi-hole resolves the `*.lab.local` app records to `192.168.68.101`. The browser sends the requested hostname to NGINX, which picks the web backend. Pi-hole receives DNS queries directly and sees each LAN client's IP.

## Available Services

| Service                                                      | Purpose                                                   | Runtime | Compose file                  | Access                                              | Service doc                             |
| ------------------------------------------------------------ | --------------------------------------------------------- | ------- | ----------------------------- | --------------------------------------------------- | --------------------------------------- |
| NGINX | Shared web proxy and PostgreSQL TCP listener | Swarm | `services/nginx/compose.yaml` | Ports `80`, `443`, and `5432` | [Docs](services/nginx/README.md) |
| [Portainer](https://www.portainer.io) | Docker management UI | Swarm | `services/portainer/compose.yaml` | `https://portainer.lab.local/` | [Docs](services/portainer/README.md) |
| Monitoring | Prometheus, Grafana, Node Exporter, and Blackbox Exporter | Swarm | `services/monitoring/compose.yaml` | `https://grafana.lab.local/` | [Docs](services/monitoring/README.md) |
| [Homelab Portal](https://github.com/kmasouri/homelab-portal) | Static app launcher and bookmark portal | Swarm | `services/portal/compose.yaml` | `https://portal.lab.local/` | [Docs](services/portal/README.md) |
| [Postgres](https://www.postgresql.org) | PostgreSQL database | Swarm | `services/postgres/compose.yaml` | `postgres.lab.local:5432` | [Docs](services/postgres/README.md) |
| [Pi-hole](https://pi-hole.net) | Network-wide DNS ad blocking | Compose | `services/pihole/compose.yaml` | `https://pihole.lab.local/admin/` | [Docs](services/pihole/README.md) |
| [Home Assistant](https://www.home-assistant.io)              | Home automation platform                                  | Compose | `services/homeassistant/compose.yaml`  | `http://<node-ip>:8123`                             | [Docs](services/homeassistant/README.md) |

Run deployment commands from the repository root. Each service's README is linked in the table.
