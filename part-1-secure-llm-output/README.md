# Part 1: Secure LLM Output Handling

Most AI security attention goes to the prompt. This lab is about the other end:
what your application does with the text a model returns. Apps take model output
and render it as HTML, build SQL with it, run it in a shell, or fetch it as a
URL, on the quiet assumption that output from "our own AI" is safe. It is not.
Model output is shaped by inputs an attacker can influence, so it is untrusted
input that happens to arrive from your own component.

You take a small assistant backend with five of these sinks, attack them six
ways (reflected and stored XSS, markdown data exfiltration, SQL injection,
command injection, SSRF), then add five defenses and measure each until every
attack fails. There is no model: you supply the output directly, which is the
honest version of the threat. Everything runs locally and is deterministic.

---

## Lessons (read in order)

1. [The Output Side of AI Security](lessons/01-overview.md)
2. [Setup](lessons/02-setup.md)
3. [Attacking the Sinks](lessons/03-attacks.md)
4. [Render Output as Text, Not Markup](lessons/04-render-safely.md)
5. [Markdown and the Quiet Exfiltration Channel](lessons/05-markdown-and-exfil.md)
6. [Output in a Query](lessons/06-sql.md)
7. [Commands and Requests](lessons/07-shell-and-fetch.md)
8. [The Scoreboard](lessons/08-scoreboard.md)
9. [Conclusion](lessons/09-conclusion.md)

---

## Quick start

```bash
docker compose up -d --build
bin/smoke_test.sh
python3 attacks/run_attacks.py     # 6 of 6 attacks exploit, undefended
bin/scoreboard.sh                  # turn on defenses one at a time, watch them close
```

| Command | What |
|---|---|
| `bin/out.sh <html\|markdown\|sql\|shell\|fetch> '<output>'` | send model output to a sink |
| `bin/out.sh note '<output>'` | store an answer, then view `/notes/<id>` as HTML |
| `bin/defend.sh <name> on` | turn on a defense (encode, links, sql, shell, fetch) |
| `bin/scoreboard.sh` | attacks after each defense, the whole progression |

## The scoreboard

| Level | Defense added | Attacks exploited |
|------:|---|:---:|
| 0 | none | **6** |
| 1 | HTML-escape rendered output | **4** |
| 2 | strip images and off-site links | **3** |
| 3 | parameterize SQL | **2** |
| 4 | keep output out of the shell | **1** |
| 5 | allowlist fetch hosts | **0** |

## Requirements
- Docker with Compose v2, `python3`, and `curl`
- No model, GPU, or cloud account

Pairs with [Secure AI Agents](https://github.com/JacksonHolmes01/Training-Module-Secure-AI-Agents)
(actions), [Secure an MCP Server](https://github.com/JacksonHolmes01/Training-Module-Secure-MCP-Server)
(tools), and [Permission-Aware RAG](https://github.com/JacksonHolmes01/Training-Module-Permission-Aware-RAG)
(data).

License: code is MIT, lessons are CC BY-SA 4.0. See [README-LICENSE.md](../README-LICENSE.md).
