# 8. The Scoreboard

Watch the whole progression at once:

```bash
bin/scoreboard.sh
```

It runs the six attacks at each level, adding one defense each time:

| Level | Defense added | Attacks exploited |
|------:|---|:---:|
| 0 | none (baseline) | **6** |
| 1 | HTML-escape rendered output | **4** |
| 2 | strip images and off-site links | **3** |
| 3 | parameterize SQL | **2** |
| 4 | keep output out of the shell | **1** |
| 5 | allowlist fetch hosts | **0** |

Each drop is a sink closing:

- **6 to 4 (escape on render).** One defense, two attacks, because reflected and
  stored XSS are the same bug (output rendered as markup) at two lifetimes. Fix
  the render and both close.
- **4 to 3 (strip active markdown).** The no-click exfiltration channel. The one
  most teams never think of, because it hides inside a formatting feature.
- **3 to 2 (parameterize SQL).** The oldest injection on the list, revived by
  natural-language-to-SQL.
- **2 to 1 (output out of the shell).** Command injection, the first of the two
  action sinks where the right move is to not build the dangerous thing at all.
- **1 to 0 (allowlist fetch).** SSRF, where application and network defenses have
  to agree.

## The shape of the lesson

Notice what every defense has in common, and what none of them is. Not one of
them asks the model for better output. Not one of them inspects the output to
decide if it "looks malicious." Each one changes what the *application* does with
the output at a specific sink: render it as text, strip active markup,
parameterize the query, drop the shell, allowlist the host.

That is the whole discipline of output handling:

> The model's output is untrusted input. Secure it at the sink, the way you would
> secure any untrusted input that reached that sink, and never by trusting the
> source.

Six classic web vulnerabilities, each delivered through a model instead of
through a form field, each closed by the same control it has always needed. The
model changed the delivery vehicle. It did not change the defense.

Next: [Conclusion](09-conclusion.md).
