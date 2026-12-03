# Secure LLM Output Handling: A Hands-On Lab

Most AI security content is about the prompt going in. This lab is about the
text coming out, and what your application does with it. Real apps take a
model's output and render it as HTML, build a SQL query with it, run it in a
shell, or fetch it as a URL, trusting it because it came from "our own AI." That
trust is the vulnerability. A model's output is shaped by documents, tool
results, and messages an attacker can influence, so it is untrusted input that
happens to arrive from your own component.

You take a small assistant backend with five of these output sinks, **attack
them six ways** (reflected and stored XSS, markdown data exfiltration, SQL
injection, command injection, and SSRF), then add **five defenses** and measure
each until every attack fails. There is no language model: you supply the output
directly, which is the honest version of the threat (the injection and agent
labs already prove a model can be made to emit any string). Everything runs
locally in three small containers and every result is deterministic.

## Get started

```bash
git clone https://github.com/JacksonHolmes01/Training-Module-Secure-LLM-Output.git
cd Training-Module-Secure-LLM-Output/part-1-secure-llm-output
```

Then open [Part 1](part-1-secure-llm-output/README.md).

## The scoreboard

| Level | Defense added | Attacks exploited |
|------:|---|:---:|
| 0 | none | **6** |
| 1 | HTML-escape rendered output | **4** |
| 2 | strip images and off-site links | **3** |
| 3 | parameterize SQL | **2** |
| 4 | keep output out of the shell | **1** |
| 5 | allowlist fetch hosts | **0** |

Six classic web vulnerabilities, each delivered through a model instead of a
form field, each closed by the control it has always needed. The model changed
the delivery vehicle, not the defense.

## Related

This lab secures what a model **produces**. Its companions secure the rest of an
AI system:

- [Secure AI Agents](https://github.com/JacksonHolmes01/Training-Module-Secure-AI-Agents):
  the **actions** an agent takes.
- [Secure an MCP Server](https://github.com/JacksonHolmes01/Training-Module-Secure-MCP-Server):
  the **tools** a model connects to.
- [Permission-Aware RAG](https://github.com/JacksonHolmes01/Training-Module-Permission-Aware-RAG):
  the **data** a model retrieves.

## License

Code is **MIT**. Lessons are **CC BY-SA 4.0**. See [README-LICENSE.md](README-LICENSE.md).
