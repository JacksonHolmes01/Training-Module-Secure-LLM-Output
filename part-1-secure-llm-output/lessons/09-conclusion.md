# 9. Conclusion

You took an app that trusted its model's output and turned that trust into six
real exploits, then closed every one by handling the output as untrusted input
at each sink. The switches were never the point. The habit is.

## What to carry out of here

**Model output is untrusted input.** It is shaped by documents, tool results,
web pages, and user messages that an attacker can influence, so it carries the
same risk as a raw request body. The fact that it arrived from your own
component changes nothing. This single reframing is the whole lesson; everything
else follows from it.

**The vulnerabilities are not new.** XSS, data exfiltration, SQL injection,
command injection, SSRF: these are the classic web bugs, with their classic
fixes. The model is a new way to deliver the payload, not a new class of flaw.
That is good news. The defensive engineering already exists and is well
understood.

**Secure the sink, not the source.** Every fix here acted at the point where
output met a dangerous context: encode for HTML, sanitize active markup,
parameterize queries, pass arguments instead of command lines, allowlist
outbound hosts. None of them asked the model to behave. You cannot prompt your
way out of insecure output handling, because the model cannot reliably tell your
intent from an attacker's, and even a well-behaved model can be made to emit a
single hostile string.

**Contextual encoding is the core skill.** The same string is safe in one place
and dangerous in another. Output destined for HTML body, an HTML attribute, a
URL, SQL, a shell, or a filesystem path each needs its own handling. Decide what
the output *is*, then encode it for exactly where it is going.

**Defense in depth still applies.** An allowlist plus network segmentation for
SSRF; escaping plus a content security policy for XSS; parameterized queries plus
least-privilege database accounts. One layer catches what another misses.

## How this fits the rest

This lab secured what a model *produces*. Its companions secure the other sides
of an AI system:

- [Secure AI Agents](https://github.com/JacksonHolmes01/Training-Module-Secure-AI-Agents):
  the **actions** an agent takes through tools.
- [Secure an MCP Server](https://github.com/JacksonHolmes01/Training-Module-Secure-MCP-Server):
  the **tools** a model connects to.
- [Permission-Aware RAG](https://github.com/JacksonHolmes01/Training-Module-Permission-Aware-RAG):
  the **data** a model retrieves.

Input, retrieval, tools, actions, and now output: the same habit of mind runs
through all of them. Treat every boundary the model touches as a trust boundary,
and secure it with the control that boundary has always needed.

## Tear down

```bash
docker compose down -v
```

Re-running `docker compose up -d --build` starts fresh.
