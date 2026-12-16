"""The predefined queries: every fixed path through the tables, kept as data (Architecture AD-23).

Each is one file under tools/queries/, one statement, with a header of comment lines:

    -- name: <the file's name without .sql>
    -- purpose: <one sentence; printed above the query's result>
    -- parameters: <:name what it is; :other what it is>   (or: none)
    -- kind: <free text that groups queries, for example "scope" or "unit logical-table">   (optional)
    -- order: <a number; queries of one kind run in this order>                             (optional)
    -- needs-table: <tables, separated by commas, that the statement reads and that a Knowledge Base may
                    not hold yet>; a command that honours it skips the query, and says so, when one is
                    missing (the queries of kind "use" and "use fact")                     (optional)
    -- <any other word>: <a fact the command that runs this kind of query reads>            (optional)
    SELECT ...

A header line is "-- <one word>: <text>"; the header ends at the first line that is not one. Every key is
kept in Query.header, so a command can define keys of its own (the scope queries have "stage").

The tools name no table and no column of the Knowledge Base; these files do. A person can read one and
paste its statement into any SQLite program, giving the parameters by name.
"""
import os

from kb_store import Stop

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "queries")


class Query:
    def __init__(self, name, purpose, parameters, kind, order, sql, path, header):
        self.header = header              # every header line, key -> text
        self.name = name
        self.purpose = purpose
        self.parameters = parameters      # the names, without the colon, in the order the header gives them
        self.kind = kind
        self.order = order
        self.sql = sql
        self.path = path


def parse(path):
    with open(path, "r", encoding="utf-8") as handle:
        lines = handle.read().split("\n")
    header = {}
    body = 0
    for body, line in enumerate(lines):
        key, colon, value = line[3:].partition(":")
        if not line.startswith("-- ") or not colon or not key or " " in key:
            break
        header[key] = value.strip()
    else:
        body += 1
    name = os.path.basename(path)[:-len(".sql")]
    if header.get("name") != name:
        raise Stop("%s: the header must begin with '-- name: %s'" % (path, name))
    if not header.get("purpose"):
        raise Stop("%s: the header has no '-- purpose:' line" % path)
    if "parameters" not in header:
        raise Stop("%s: the header has no '-- parameters:' line (write 'none' when there are none)" % path)
    names = []
    if header["parameters"].lower() != "none":
        for part in header["parameters"].split(";"):
            word = part.strip().split(" ")[0]
            if not word.startswith(":") or len(word) < 2:
                raise Stop("%s: each parameter is written ':name what it is', several separated by ';'" % path)
            names.append(word[1:])
    sql = "\n".join(lines[body:]).strip()
    while sql.endswith(";"):
        sql = sql[:-1].rstrip()
    if not sql:
        raise Stop("%s holds no statement" % path)
    try:
        order = int(header.get("order", "0"))
    except ValueError:
        raise Stop("%s: '-- order:' must be a whole number" % path)
    return Query(name, header["purpose"], names, header.get("kind", ""), order, sql, path, header)


def get(name):
    path = os.path.join(FOLDER, name + ".sql")
    if not os.path.isfile(path):
        raise Stop("there is no predefined query '%s' (%s)" % (name, path))
    return parse(path)


def all_queries():
    """Every predefined query, by kind, then order, then name."""
    found = [parse(os.path.join(FOLDER, f)) for f in sorted(os.listdir(FOLDER)) if f.endswith(".sql")]
    found.sort(key=lambda q: (q.kind, q.order, q.name))
    return found


def of_kind(kind):
    return [q for q in all_queries() if q.kind == kind]


NEEDS_TABLE = "needs-table"


def needed_tables(query):
    """The tables the header line '-- needs-table:' names, in its order."""
    return [name.strip() for name in query.header.get(NEEDS_TABLE, "").split(",") if name.strip()]


def missing(db, query):
    """The tables a query needs (its '-- needs-table:' line) that the database does not hold."""
    held = {name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")}
    return [name for name in needed_tables(query) if name not in held]


def run(db, name, parameters=None):
    """(column names, rows) of a predefined query. Parameters are given by name."""
    query = name if isinstance(name, Query) else get(name)
    given = dict(parameters or {})
    missing = [p for p in query.parameters if p not in given]
    if missing:
        raise Stop("the query %s needs the parameter :%s" % (query.name, missing[0]))
    cursor = db.execute(query.sql, {p: given[p] for p in query.parameters})
    return [d[0] for d in cursor.description or []], cursor.fetchall()
