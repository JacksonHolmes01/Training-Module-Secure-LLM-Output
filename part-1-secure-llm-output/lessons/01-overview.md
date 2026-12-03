# 1. The Output Side of AI Security

Most AI security attention goes to the input: the prompt, the injection, the
jailbreak. This lab is about the other end, the moment a model's output comes
back and your application does something with it. That moment is where a
language model stops being a text generator and becomes a way to run code,
query a database, or reach an internal network, because applications take model
output and feed it straight into HTML, SQL, a shell, or an HTTP client.

The assumption that makes this dangerous is quiet and almost universal: the
output came from our own AI, so it is safe. It is not. A model's output is
shaped by its input, and its input includes documents, web pages, tool results,
and user messages that an attacker can influence. You have seen in the injection
and agent labs that a model can be made to say anything. So treat everything a
model emits exactly the way you treat a raw HTTP request body: **untrusted input
that happens to arrive from your own component.** This is OWASP's "insecure
output handling," and it turns classic web vulnerabilities into AI
vulnerabilities, with the model as the delivery vehicle.

## The service in this lab

A small assistant backend with the five features teams actually build on top of
a model. You hand it a piece of model output and a sink, and it does what a real
app would do with it:

| Sink | The feature | The classic bug it becomes |
|---|---|---|
| `html` | show the answer in a page | cross-site scripting (XSS) |
| `markdown` | render a formatted answer | data exfiltration through an image |
| `sql` | "find the customer named ..." | SQL injection |
| `shell` | a diagnostics / "run this" helper | command injection |
| `fetch` | "summarize this page" | server-side request forgery (SSRF) |

There is no model. You supply the output directly, which is the honest version
of the threat: assume the model can be made to produce any string (the earlier
labs prove it), and study what your code does with that string. Everything runs
locally, the "internet" is two containers on a private network, and every result
is deterministic.

## What you will do

1. Attack all five sinks (six attacks, since XSS comes in a reflected and a
   stored form) and watch each one produce a real effect: a live script, a leaked
   API key, an executed command, a secret pulled off an internal host (Lesson 3).
2. Turn on five defenses, one at a time, each matched to the sink it protects:
   - **escape on render**, so output becomes text, not markup (Lesson 4),
   - **strip active markup from markdown**, so a rendered answer cannot beacon
     data out (Lesson 5),
   - **parameterize queries**, so output is a value and never code (Lesson 6),
   - **keep output out of the shell** and **allowlist the fetch tool**, so output
     cannot become a command or an arbitrary request (Lesson 7).
3. Watch the scoreboard go from six exploits to zero (Lesson 8).

The throughline, worth stating before you start: you cannot fix any of this by
improving the prompt. The defense is never "ask the model for safe output." It
is to handle whatever output arrives the way you would handle any untrusted data
at that sink.

Next: [Setup](02-setup.md).
