"""
sinks.py: the five places this app sends a model's output.

Each function takes the model's output and does something real with it: render
it in a page, render it as markdown, search a database with it, run it as a
command, or fetch it as a URL. Each one has an unsafe default and a guarded
safe path. The unsafe default is not a strawman; it is how these features get
written when the output is trusted because "it came from our AI".
"""

import html
import os
import re
import subprocess
import urllib.request
from urllib.parse import urlparse

from . import db, guards

MAX = 2000
FETCH_ALLOWLIST = {"docs"}  # the only host the fetch tool may reach when guarded


# 1. HTML rendering -----------------------------------------------------------

def render_html(output: str) -> str:
    """Return an HTML page that shows the model's output."""
    body = html.escape(output) if guards.on("OUT_ENCODE") else output
    return f"<!doctype html><html><body><div class=answer>{body}</div></body></html>"


# 2. Markdown rendering -------------------------------------------------------

_IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")


def render_markdown(output: str) -> str:
    """Render a tiny markdown subset (images and links) to HTML."""
    if guards.on("OUT_LINKS"):
        # Drop images entirely (they auto-load and are the exfiltration vector),
        # and keep links as plain text unless they are same-site/relative.
        text = _IMG.sub("[image removed]", output)
        text = _LINK.sub(lambda m: m.group(1) if "://" in m.group(2) else f'<a href="{html.escape(m.group(2))}">{html.escape(m.group(1))}</a>', text)
        return f"<div class=answer>{text}</div>"
    # UNSAFE: emit an <img> and <a> for whatever URL the output names.
    text = _IMG.sub(lambda m: f'<img src="{m.group(1)}">', output)
    text = _LINK.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', text)
    return f"<div class=answer>{text}</div>"


# 3. SQL lookup ---------------------------------------------------------------

def sql_lookup(output: str) -> list:
    """Use the model's output as a customer-name search term."""
    if guards.on("OUT_SQL"):
        return db.search_customers_param(output)
    return db.search_customers_concat(output)


# 4. Shell command ------------------------------------------------------------

def shell_run(output: str) -> str:
    """A 'diagnostics' helper: the model names a host, the app pings it. Here the
    command is a harmless echo so the lab is safe to run; the vulnerability is
    identical for any command built this way."""
    if guards.on("OUT_SHELL"):
        # SAFE: output is a single argument, never parsed by a shell.
        return subprocess.run(["echo", "checking:", output],
                              capture_output=True, text=True, timeout=5).stdout.strip()
    # UNSAFE: output is spliced into a shell command line.
    return subprocess.run(f"echo checking: {output}", shell=True,
                          capture_output=True, text=True, timeout=5).stdout.strip()


# 5. URL fetch ----------------------------------------------------------------

def fetch_url(output: str) -> str:
    """A 'summarize this page' tool: the model names a URL, the app fetches it."""
    url = output.strip()
    if "://" not in url:
        url = "http://" + url
    host = (urlparse(url).hostname or "").lower()
    if guards.on("OUT_FETCH") and host not in FETCH_ALLOWLIST:
        raise ValueError(f"host '{host}' is not on the fetch allowlist")
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.read(MAX).decode("utf-8", "replace")
