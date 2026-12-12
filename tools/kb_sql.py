"""sql: run one SELECT and print what it gave. It fetches; it does not answer (Architecture AD-19)."""
import sqlite3
import sys
import time

import kb_citations
import kb_store
from kb_store import Stop

CUT = 300
SECONDS = 60

HELP = """usage: python tools/kb.py sql "<one SELECT statement>" [--limit <n>] [--full] [--area "<name>"]
                               [--knowledge <folder>]
       python tools/kb.py sql --file <query.sql> [...]

Runs one SELECT (or WITH ... SELECT) on the Knowledge Base database and prints the query, the number
of rows it gave, and the rows up to the limit. A value that is a row identifier is printed as a
citation, ready to copy. Nothing can be changed through this command.

  --limit <n>            how many rows to print (default: 10). The count is always of all rows.
  --full                 print long values whole (default: cut at 300 characters)
  --file <query.sql>     read the statement from a file; use it when quoting on the command line is awkward
  --area <name>          query the database of one subject area instead of the whole Knowledge Base: the same
                         tables with only the rows that subject area needs (it is cut first when missing or old)
  --knowledge <folder>   the knowledge folder (default: knowledge)

Start from the schema, not from memory:
  python tools/kb.py sql "SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0"
  python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = '<table>'" --limit 60 --full
  python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', '<table>')" --limit 30 --full

Two column names of the schema tables are words of SQL: write them [table] and [column].
Text is compared with single quotes: WHERE name = 'SAMP_REVENUE_F'. Every column is text; use
CAST(x AS INTEGER) to compare or sort as numbers. A list column cannot be joined on as it is: use its
table <table>__<column> (the key of the row that holds the list, position, value, value_table)."""

ALLOWED = None


def _allowed():
    global ALLOWED
    if ALLOWED is None:
        ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
        recursive = getattr(sqlite3, "SQLITE_RECURSIVE", 33)
        ALLOWED.add(recursive)
    return ALLOWED


def _authorize(action, arg1, arg2, database, source):
    if action in _allowed():
        if action == sqlite3.SQLITE_FUNCTION and (arg2 or "").lower() in ("load_extension", "writefile", "readfile", "edit"):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def first_word(statement):
    """The first word of the statement, after blank space and comments."""
    text = statement
    while True:
        text = text.lstrip()
        if text.startswith("--"):
            text = text.partition("\n")[2]
        elif text.startswith("/*"):
            text = text.partition("*/")[2]
        else:
            break
    word = ""
    for c in text:
        if not (c.isalpha() or c == "_"):
            break
        word += c
    return word.upper()


def run_query(db, statement):
    """(column names, all rows) of one read-only SELECT; raises Stop with the reason otherwise."""
    statement = statement.strip()
    while statement.endswith(";"):
        statement = statement[:-1].rstrip()
    if not statement:
        raise Stop("no query given. Run: python tools/kb.py sql --help")
    if first_word(statement) not in ("SELECT", "WITH"):
        raise Stop("refused: sql runs one SELECT (or WITH ... SELECT) and nothing else. The database was not changed.")
    started = time.time()

    def too_long():
        return 1 if time.time() - started > SECONDS else 0

    db.set_authorizer(_authorize)
    db.set_progress_handler(too_long, 100000)
    try:
        cursor = db.execute(statement)
        names = [d[0] for d in cursor.description or []]
        rows = cursor.fetchall()
    except (sqlite3.Warning, sqlite3.ProgrammingError) as error:
        if "one statement" in str(error):
            raise Stop("refused: more than one statement. sql runs one SELECT at a time. The database was not changed.")
        raise Stop("the database refused the query: %s" % error)
    except sqlite3.DatabaseError as error:
        message = str(error)
        if "not authorized" in message or "prohibited" in message or "readonly" in message:
            raise Stop("refused: sql runs one SELECT (or WITH ... SELECT) and nothing else (%s). "
                       "The database was not changed." % message)
        if "interrupted" in message:
            raise Stop("the query ran for more than %d seconds and was stopped. Narrow it: count first, "
                       "add one join at a time." % SECONDS)
        raise Stop(message + "\n" + hint(message))
    finally:
        db.set_authorizer(None)
        db.set_progress_handler(None, 0)
    return names, rows


def hint(message):
    if "no such table" in message:
        return ("to see the tables:  python tools/kb.py sql \"SELECT [table], rows FROM kb_tables\" --limit 100")
    if "no such column" in message:
        return ("to see a table's columns:  python tools/kb.py sql \"SELECT [column], meaning FROM schema "
                "WHERE [table] = '<table>'\" --limit 60\n"
                "text is compared with single quotes ('like this'); the column names table and column are written "
                "[table] and [column]")
    if "syntax error" in message:
        return ("the column names table and column are words of SQL: write them [table] and [column]. "
                "Text goes in single quotes.")
    return "run: python tools/kb.py sql --help"


def show(value, ids, full):
    """One value as printed: a row identifier as a citation, a line break as \\n, a long value cut."""
    if value is None:
        return "(null)"
    text = str(value)
    if text == "":
        return "(empty)"
    if text in ids:
        return kb_citations.cite(text)
    shown = text.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n") if ("\n" in text or "\r" in text) else text
    if not full and len(shown) > CUT:
        shown = shown[:CUT] + " ... (%d characters in all; --full shows them)" % len(shown)
    return shown


def known_ids(db, rows):
    """Which of the values in the rows to print are row identifiers."""
    values = sorted({str(v) for row in rows for v in row if isinstance(v, str) and v and len(v) < 2000})
    ids = set()
    for start in range(0, len(values), 400):
        part = values[start:start + 400]
        marks = ", ".join("?" * len(part))
        ids.update(r[0] for r in db.execute("SELECT DISTINCT id FROM %s WHERE id IN (%s)" % (kb_store.KB_IDS, marks), part))
    return ids


def command_sql(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    limit_text = kb_store.take_option(argv, "--limit", "10")
    full = kb_store.take_flag(argv, "--full")
    path = kb_store.take_option(argv, "--file")
    area = kb_store.take_option(argv, "--area")
    try:
        limit = int(limit_text)
    except ValueError:
        raise Stop("--limit needs a whole number, not '%s'" % limit_text)
    if limit < 0:
        raise Stop("--limit cannot be negative")
    if path is not None:
        if argv:
            raise Stop("give the query or --file, not both")
        try:
            with open(path, "r", encoding="utf-8") as handle:
                statement = handle.read()
        except OSError as error:
            raise Stop("cannot read %s: %s" % (path, error.strerror or error))
    else:
        unknown = [a for a in argv if a.startswith("--") and " " not in a]
        if unknown:
            raise Stop("unknown option %s. Run: python tools/kb.py sql --help" % unknown[0])
        statement = " ".join(argv)
    if area is None:
        db = kb_store.open_database(paths)
    else:
        import kb_areas
        db = kb_areas.open_area(paths, area)
    try:
        names, rows = run_query(db, statement)
        shown = rows[:limit]
        ids = known_ids(db, shown)
    finally:
        db.close()
    print("query: %s" % " ".join(statement.split()))
    if not rows:
        print("rows:  0")
        print("note:  no row matched. This is not proof that the thing does not exist: check the spelling and "
              "the letter case, the watch-outs of the tables used, and the tables errors and unparsed.")
        if kb_citations.OPEN in statement:
            print("note:  the query holds a citation. In a query a row identifier is written without the square "
                  "brackets and without the kb: at the start; with them it matches nothing.")
        return 0
    more = len(rows) - len(shown)
    print("rows:  %d%s" % (len(rows), "" if not more else
                           " (showing %d; %d more: use --limit %d, or narrow the query)" % (len(shown), more, len(rows))))
    if len(names) == 1:
        print("column: %s" % names[0])
        for number, row in enumerate(shown, start=1):
            print("%d. %s" % (number, show(row[0], ids, full)))
    else:
        for number, row in enumerate(shown, start=1):
            print("%d." % number)
            for name, value in zip(names, row):
                print("   %s: %s" % (name, show(value, ids, full)))
    return 0
