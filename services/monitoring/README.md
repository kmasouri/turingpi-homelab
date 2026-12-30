# Monitoring

## About

The monitoring stack provides Prometheus for metrics collection, Grafana for dashboards and log search, exporters for host and NGINX metrics, Blackbox Exporter for endpoint probing, and Loki with Alloy for container logs.

## Deployment

| Field | Value |
| --- | --- |
| Runtime | Swarm |
| Compose file | `services/monitoring/compose.yaml` |
| Stack name | `monitoring` |
| Deploy | `sudo docker stack deploy -c services/monitoring/compose.yaml monitoring` |
| Update | `sudo docker stack deploy -c services/monitoring/compose.yaml monitoring` |
| Stop | `sudo docker stack rm monitoring` |
| Access | `https://prometheus.lab.local/`, `https://grafana.lab.local/`, `https://blackbox.lab.local/`, `https://node-exporter.lab.local/metrics` |
| Persistent data | Stack volumes `prometheus_volume`, `grafana_volume`, `loki_volume`, and `alloy_volume`. Docker prefixes their names with `monitoring_`. |

## Container logs

Alloy runs once per Linux Swarm node. It reads that node's container stdout and stderr through the Docker socket and forwards logs to Loki over the monitoring overlay. Loki stores logs on `computer-1` and removes entries older than 90 days. Alloy's local volume retains its read positions across restarts.

Open [Grafana Explore](https://grafana.lab.local/explore), select **Loki**, and choose a time range. These queries show NGINX and Portainer logs.

```logql
{service_name="nginx_nginx"}
{service_name="portainer_portainer"}
```

Filter NGINX requests for a particular hostname or HTTP response.

```logql
{service_name="nginx_nginx"} |= "portainer.lab.local"
{service_name="nginx_nginx"} |= " 502 "
```

Use `{job="docker"}` to search all collected containers. The `host` label identifies the node, `service_name` identifies the Swarm or Compose service, and `container` identifies the individual container.

The Docker socket gives Alloy access to the local Docker daemon. Loki and Alloy listen on the internal overlay. NGINX access logs include the requested hostname, response code, request duration, and backend response.

Swarm distributes `loki.yaml` and `config.alloy` as Docker configs, including to new nodes. Docker configs are immutable. When changing one, rename its key in both the top-level `configs` section and the service's `source` reference before redeploying.

## Notes

- Node Exporter runs globally, with one instance per node.
- Prometheus scrapes internal Swarm addresses. It discovers each Node Exporter task by DNS.
- Grafana's Prometheus data source is configured in `grafana-datasources.yaml` using the internal overlay address. Its UID matches the existing dashboards and alert rules. Grafana generates links using `https://grafana.lab.local/`.
- NGINX Prometheus Exporter reads `http://nginx_nginx:8080/stub_status` over the monitoring overlay. Prometheus scrapes the exporter on port `9113`. Try `nginx_connections_active` for current connections or `rate(nginx_http_requests_total[5m])` for HTTP requests per second.
- Blackbox probes the HTTPS routes through NGINX. Create the `homelab_tls_certificate` Swarm secret before deploying this stack. See [NGINX deployment](../nginx/README.md#deployment).
- If image tags already exist locally and you want to force refresh the running tasks, use `sudo docker service update --force <service-name>`.
