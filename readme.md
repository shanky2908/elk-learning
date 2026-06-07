# ELK + FastAPI Logging Demo

A minimal project demonstrating a local ELK (Elasticsearch, Logstash, Kibana) pipeline with a FastAPI app that sends JSON logs to Logstash.

**Contents**
- `docker-compose.yml` — starts Elasticsearch, Logstash, and Kibana
- `logstash.conf` — Logstash pipeline (input → output)
- `app.py` — FastAPI application that sends request logs to Logstash
- `requirements.txt` — Python dependencies

**Prerequisites**
- Docker / Docker Desktop (macOS)
- Python 3.8+

**Quick start**
1. Start the ELK stack:

```bash
docker compose up -d
```

2. (Optional) Create and activate a virtual environment, then install Python deps:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

3. Run the FastAPI app (example using `uvicorn`):

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

4. Exercise the app:

```bash
curl http://localhost:8000/
curl http://localhost:8000/error
```

Logs are sent from the app to Logstash and (if successfully indexed) appear in Elasticsearch and Kibana.

**How the pipeline works**
- `app.py` opens a TCP connection to Logstash and sends newline-delimited JSON events.
- `logstash.conf` listens on the configured TCP port and forwards events to Elasticsearch.
- Kibana reads data from Elasticsearch and provides the web UI at `http://localhost:5601`.

**Verify logs**
- Check Logstash's stdout for parsed events:

```bash
docker compose logs -f logstash
```

- Check Elasticsearch indices:

```bash
curl http://localhost:9200/_cat/indices?v
```

- In Kibana create a data view / index pattern `python-logs-*` (Discover) and search for `status_code:200` or `status_code:500`.

**Common issues & quick fixes**
- Port mismatch: if `docker-compose.yml` maps Logstash externally to `5001` but `app.py` is configured to use `5000`, update one side. The project example uses Logstash on host port `5001` and `app.py` is configured to use that port.
- Newline-delimited JSON: `app.py` appends `\n` to each JSON event so Logstash's `json_lines` codec can parse it.
- Elasticsearch security: this demo disables Elasticsearch security (`xpack.security.enabled=false`). Remove `user`/`password` in `logstash.conf` for this setup.

**Useful commands**
- Start everything: `docker compose up -d`
- Stop: `docker compose down`
- View Kibana: `http://localhost:5601`
- View Elasticsearch API: `http://localhost:9200`

**Files to review**
- `docker-compose.yml` — container orchestration
- `logstash.conf` — pipeline config mounted into Logstash
- `app.py` — request logging middleware

If you'd like, I can: add a durable logging handler, persist timestamps for Kibana time filtering, or switch Logstash to listen on a different port. Which would you prefer next?

