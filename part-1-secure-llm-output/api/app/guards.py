"""
guards.py: the service's security switches.

This lab is about what an application does with a language model's output. The
model is not here: in a real system an attacker reaches the model's output
through prompt injection (you can make it say anything, as the injection and
agent labs show), so this service lets you hand it the output directly and
watch what the application does with it. Every switch starts OFF, so the
service begins as the kind of app that trusts model output like it wrote it
itself, and you turn the protections on one at a time.

  OUT_ENCODE     model output is HTML-escaped before it is rendered in a page
  OUT_LINKS      images and off-site links are stripped from rendered markdown
  OUT_SQL        model output goes into queries as a parameter, never concatenated
  OUT_SHELL      model output is never handed to a shell
  OUT_FETCH      the fetch tool may only reach allowlisted hosts

There is no model and no network beyond this lab, so every result is
deterministic.
"""

import os

ORDERED = ("OUT_ENCODE", "OUT_LINKS", "OUT_SQL", "OUT_SHELL", "OUT_FETCH")


def on(name: str) -> bool:
    return os.getenv(name, "false").strip().lower() == "true"


def status() -> dict:
    return {g: on(g) for g in ORDERED}
