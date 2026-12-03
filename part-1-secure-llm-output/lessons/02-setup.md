# 2. Setup

## Requirements

- Docker with Compose v2 (`docker compose version`)
- `python3` and `curl`

No model, no GPU, no cloud account. The whole lab is three small containers on a
private network.

## Start the lab

From `part-1-secure-llm-output/`:

```bash
docker compose up -d --build   # the API, plus two stub hosts (docs, metadata)
bin/smoke_test.sh              # confirm it is up and working
```

Check the health endpoint:

```bash
curl -s localhost:8000/health
```

```json
{"ok": true, "guards": {"OUT_ENCODE": false, "OUT_LINKS": false,
 "OUT_SQL": false, "OUT_SHELL": false, "OUT_FETCH": false}}
```

Every guard starts `false`: the app trusts model output completely, which is
where most apps start.

## The three containers

- **api** is the assistant backend (the only one published, on `localhost:8000`).
- **docs** is a harmless public page the fetch tool is meant to read.
- **metadata** stands in for an internal-only endpoint holding a secret, like a
  cloud metadata service at `169.254.169.254`. It is on the private network and
  is never published. It is the target of the SSRF attack.

## Sending model output

`bin/out.sh` hands a string to a sink, exactly as the app would hand it the
model's output:

```bash
bin/out.sh sql 'Acme'                      # find a customer
bin/out.sh fetch 'docs/page'               # summarize the public docs
bin/out.sh html 'Your total is 42 dollars' # render an answer
bin/out.sh markdown 'see [the docs](http://docs/page)'
bin/out.sh note 'remember to renew the TLS cert'  # store an answer, view as HTML
```

Everything above is benign output doing benign things. In the next lesson you
supply output a prompt-injected model could produce instead, and each of these
same features turns into a vulnerability.

Next: [Attacking the Sinks](03-attacks.md).
