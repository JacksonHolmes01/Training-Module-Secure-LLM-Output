# 7. Commands and Requests

The last two sinks turn model output into an action: a shell command and an
outbound HTTP request. They are the most dangerous on the list, because the
effect is not confined to a page or a query. They also teach the same lesson
from two angles, so take them together.

## Keep output out of the shell

```bash
bin/defend.sh shell on
python3 attacks/run_attacks.py
```

```
command-injection    safe       output never reached a shell
...
1 of 6 attacks exploited.
```

The unsafe diagnostics helper runs its command through a shell with the output
spliced in:

```python
subprocess.run(f"echo checking: {output}", shell=True, ...)
```

A shell parses `;`, `|`, `$(...)`, backticks, `&&`, and more, so model output
becomes a sequence of commands. The safe version passes an argument list and no
shell:

```python
subprocess.run(["echo", "checking:", output], ...)   # no shell=True
```

Now `output` is a single argument to one program. The shell metacharacters are
just characters in a string; there is no shell to interpret them. The injected
`; echo $((40000+2))` is printed literally instead of evaluated.

The deeper point: **the safest handling of output at a command boundary is to
not build a command from it at all.** Pass it as an argument, or better, do not
let model output pick the program or its flags. If the feature is "ping the host
the user named," validate that the output is a hostname and pass it as one
argument to `ping`; never assemble a command line.

## Allowlist the fetch tool

```bash
bin/defend.sh fetch on
python3 attacks/run_attacks.py
```

```
ssrf                 safe       host refused by allowlist
...
0 of 6 attacks exploited.
```

The "summarize this page" tool fetches whatever URL the output names. Unchecked,
that is server-side request forgery: the model can point it at the internal
`metadata` host and read a secret meant to be unreachable from the outside. The
fetch runs from inside your network, so it reaches things the user never could.

The safe version checks the host against an allowlist (`sinks.py`):

```python
if guards.on("OUT_FETCH") and host not in FETCH_ALLOWLIST:
    raise ValueError(f"host '{host}' is not on the fetch allowlist")
```

```bash
bin/out.sh fetch 'metadata/latest/meta-data'   # refused
bin/out.sh fetch 'docs/page'                    # allowed
```

In a real system the allowlist is the start, not the whole: block private and
link-local address ranges (so a public hostname that resolves to `169.254.169.254`
is still refused), resolve the name and check the resolved IP, disable redirects
to off-list hosts, and give the fetcher its own network path with no route to
internal services. SSRF is a place where application-level checks and network
segmentation have to agree, the same defense-in-depth idea as row-level security
in the RAG lab.

Both sinks come down to one rule: **output that becomes an action needs an
allowlist of what the action may do**, chosen by your code, never widened by the
output.

Next: [The Scoreboard](08-scoreboard.md).
