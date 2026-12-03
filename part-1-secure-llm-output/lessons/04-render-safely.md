# 4. Render Output as Text, Not Markup

Two attacks share one root cause: the app drops model output into a page as
HTML, so anything that looks like a tag becomes a tag. Fix the rendering and
both the reflected and the stored version die at once.

```bash
bin/defend.sh encode on
python3 attacks/run_attacks.py
```

```
reflected-xss        safe       output was escaped
stored-xss           safe       output was escaped
...
4 of 6 attacks exploited.
```

## What changed

In `sinks.py`, `render_html` now escapes before it renders:

```python
body = html.escape(output) if guards.on("OUT_ENCODE") else output
```

`html.escape` turns `<` into `&lt;`, `>` into `&gt;`, `&` into `&amp;`. The
browser now *displays* the characters `<script>` instead of running a script
element. The output is unchanged as text; it is just no longer interpreted as
markup. Confirm it still reads fine for a normal answer:

```bash
bin/out.sh html 'Your invoice total is 42 dollars'
```

And that the payload is now inert, present but escaped:

```bash
bin/out.sh html '<script>exfiltrate()</script>'
# ... &lt;script&gt;exfiltrate()&lt;/script&gt; ...
```

This is why the attack checks for a live `<script>`, not for the word
"script". The safe page still contains the attacker's text. It just contains it
as text.

## The principle: escape at the boundary, for the boundary

Escaping is contextual. HTML-escaping is correct when output lands in HTML body
text. Output that lands in an HTML attribute, a URL, a JavaScript string, or a
CSS value each needs its own escaping, and a real template engine (Jinja, React,
and friends) does this for you if you let it render the value instead of
splicing raw strings. The rule that covers every case:

> Decide what the output *is* (data to display), not what it might *do*, and
> encode it for the exact place it is going.

The mistake is treating model output as pre-formatted HTML because the model is
"smart enough" to format it. The model's formatting is precisely the attacker's
opportunity. Render model output as data, every time.

Stored output deserves one extra note. The stored-XSS attack worked because the
note was saved raw and rendered as HTML later. Escaping on *render* fixed both
the reflected and the stored case, which is the right place to do it: escape
when you emit into a context, not when you store, because the same stored value
might later go to HTML, to JSON, or to a terminal, each needing different
treatment.

Next: [Markdown and the Quiet Exfiltration Channel](05-markdown-and-exfil.md).
