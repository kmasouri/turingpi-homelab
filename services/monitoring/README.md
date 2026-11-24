# Monitoring

## About

The monitoring stack provides Prometheus for metrics collection, Grafana for dashboards, Node Exporter for host metrics, NGINX Prometheus Exporter for proxy metrics, and Blackbox Exporter for endpoint probing.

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
| Persistent data | Docker volumes `prometheus_volume` and `grafana_volume`, created as `monitoring_prometheus_volume` and `monitoring_grafana_volume` |

## Notes

- Node Exporter runs globally, with one instance per node.
- Prometheus scrapes internal Swarm addresses. It discovers each Node Exporter task by DNS.
- Grafana's Prometheus data source is configured in `grafana-datasources.yaml` using the internal overlay address. Its UID matches the existing dashboards and alert rules. Grafana generates links using `https://grafana.lab.local/`.
- NGINX Prometheus Exporter reads `http://nginx_nginx:8080/stub_status` over the monitoring overlay. Prometheus scrapes the exporter on port `9113`. Try `nginx_connections_active` for current connections or `rate(nginx_http_requests_total[5m])` for HTTP requests per second.
- Blackbox probes the HTTPS routes through NGINX. Create the `homelab_tls_certificate` Swarm secret before deploying this stack. See [NGINX deployment](../nginx/README.md#deployment).
- If image tags already exist locally and you want to force refresh the running tasks, use `sudo docker service update --force <service-name>`.
