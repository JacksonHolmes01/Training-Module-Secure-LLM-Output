# 6. Output in a Query

The "find the customer named ..." feature takes model output and builds a SQL
query with it. The unsafe version pastes the term into the query string, so the
model's text becomes part of the SQL, not just a value in it.

```bash
bin/defend.sh sql on
python3 attacks/run_attacks.py
```

```
sql-injection        safe       treated as a literal value
...
2 of 6 attacks exploited.
```

## What changed

Look at the two functions in `db.py`. The unsafe one:

```python
sql = f"SELECT name, email, plan FROM customers WHERE name LIKE '%{term}%'"
conn.execute(sql)
```

The term is model output. The attack sends:

```
' UNION SELECT name, value, 'x' FROM app_secrets --
```

which closes the string and appends a `UNION` that reads a table the feature was
never meant to touch, so a customer search returns the app's API key.

The safe one passes the term as a bound parameter:

```python
conn.execute("SELECT name, email, plan FROM customers WHERE name LIKE ?", (f"%{term}%",))
```

Now the database receives the query and the value separately. The value can only
ever be a value: the same `' UNION SELECT ...` string becomes a literal customer
name to search for (and matches nothing). The query's structure is fixed by your
code and cannot be edited by its inputs.

```bash
bin/out.sh sql "' UNION SELECT name, value, 'x' FROM app_secrets -- "
# {"rows": []}     the whole string is now just a name to look up
```

Normal searches are unaffected:

```bash
bin/out.sh sql 'Blue'
# {"rows": [{"name": "Blue Fox LLC", ...}]}
```

## The principle: separate code from data at every interpreter

SQL injection is the oldest entry on the list, and model output revives it
because "natural language to SQL" is a feature teams are rushing to ship. The
fix is the one it has always been: **never build a query by concatenating
untrusted text.** Use bound parameters, or an ORM, or a query builder, so the
structure of the command is fixed and the inputs are only ever values.

The same shape of bug and the same fix recur at every interpreter that model
output can reach: shell commands, NoSQL queries, LDAP filters, XPath,
`eval`-style template engines. If output crosses into a language, parameterize
the crossing or do not make it. The next lesson is two more interpreters where
the safest parameterization is to not cross at all.

Next: [Commands and Requests](07-shell-and-fetch.md).
