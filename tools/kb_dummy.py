"""dummy-data: made-up rows for the new tables of one subject area, from a specification.

    python tools/kb.py dummy-data --area "<subject area>" [--rows-scale <n>]

Reads only <artifacts>/subject-areas/<area>/code/dummy-data/spec.csv and writes one dummy-<table>.csv
per table beside it (Architecture AD-28, by the CSV contract of AD-8). The format of the specification
is in docs/dummy-data-spec.md; tools/fixtures/dummy-data/spec.csv is a worked example.

This module knows nothing of any source system, of the Knowledge Base or of any subject area, and it
never opens the Knowledge Base: everything it writes follows from the specification alone. The same
specification gives the same bytes on every run and on every platform: each column has its own
random.Random, seeded from the names of its table and column, only whole-number draws are taken from
it (randrange, shuffle), no clock is read and no float is used.

Exit codes: 0 written; 2 wrong usage, or the specification has problems (all are listed, nothing is
written); 3 the data was made and failed a check (the failures are listed, nothing is written).
"""
import bisect
import csv
import datetime
import decimal
import hashlib
import os
import random
import re
import sys

from kb_store import Paths, Stop, folder_name, take_flag, take_option

HEADER = ["table", "rows", "column", "type", "role", "rule", "arguments", "empty", "source"]
TYPES = ["text", "whole number", "number", "date", "date and time", "true/false"]
ROLES = ["key", "reference", "level", "measure", "attribute"]
# rule: (arguments it must have, arguments it may have)
RULES = {
    "sequence": ((), ("start", "step", "pattern")),
    "one of": (("values",), ("weights",)),
    "whole number": (("min", "max"), ()),
    "decimal": (("min", "max"), ("places",)),
    "date": (("from", "to"), ()),
    "date and time": (("from", "to"), ()),
    "pattern": (("text",), ()),
    "constant": (("value",), ()),
    "determined by": (("column",), ("values", "map")),
    "date part": (("column", "part"), ()),
    "reference": (("to",), ("spread",)),
}
RULE_NAMES = ["sequence", "one of", "whole number", "decimal", "date", "date and time", "pattern", "constant",
              "determined by", "date part", "reference"]
# rule: the types it can fill (rules not listed here are checked where they are prepared)
RULE_TYPES = {
    "sequence": ("whole number", "number", "text", "date"),
    "whole number": ("whole number", "number"),
    "decimal": ("number",),
    "date": ("date",),
    "date and time": ("date and time",),
    "pattern": ("text",),
}
SPREADS = ["even", "random", "skewed"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
# part: the types a column holding it may have
PARTS = {
    "year": ("whole number", "number", "text"),
    "quarter": ("whole number", "number", "text"),
    "month": ("whole number", "number", "text"),
    "day": ("whole number", "number", "text"),
    "weekday": ("whole number", "number", "text"),
    "month name": ("text",),
    "weekday name": ("text",),
    "year-month": ("text",),
    "year-quarter": ("text",),
}
PART_NAMES = ["year", "quarter", "month", "day", "weekday", "month name", "weekday name", "year-month",
              "year-quarter"]
MAX_ROWS = 5000000
LAST_DAY = datetime.date.max.toordinal()
FIRST_MOMENT = datetime.datetime(1, 1, 1)
LABEL = "dummy data: invented values, not from OBIEE"
FIRST_LINE = ("the first line must be a comment that says the data is invented: it begins with # and holds the "
              "word 'invented', for example: # Dummy data specification: every value is invented, nothing is real")

PLACE = re.compile(r"\{n(?::0?(\d+)d)?\}")
WHOLE = re.compile(r"-?\d+\Z")
DECIMAL = re.compile(r"-?\d+(\.\d+)?\Z")
MOMENT = re.compile(r"(\d{4})-(\d\d)-(\d\d)(?:[ T](\d\d):(\d\d)(?::(\d\d))?)?\Z")

HELP = """usage: python tools/kb.py dummy-data --area "<subject area>" [--rows-scale <n>] [--artifacts <folder>]

Makes invented rows for the new tables of one subject area. Reads only
<artifacts>/subject-areas/<area>/code/dummy-data/spec.csv and writes one dummy-<table>.csv per table
beside it. The Knowledge Base is not opened. The format of the specification: docs/dummy-data-spec.md.

  --area <name>        the subject area: its name, or the name of its folder
  --rows-scale <n>     multiply every row count by n (a number above 0); a table whose key cannot give
                       that many distinct values gets as many rows as its key can give
  --artifacts <folder> the artifacts folder (default: artifacts)

The same specification always gives the same files. A dummy-*.csv file in that folder whose table is no
longer in the specification is removed.
Exit codes: 0 written; 2 wrong usage or a specification with problems (all listed, nothing written);
3 the data failed a check (listed, nothing written)."""


class Column(object):
    def __init__(self, line, table, name):
        self.line = line
        self.table = table
        self.name = name
        self.type = None
        self.role = None
        self.rule = None
        self.args = {}
        self.empty = 0          # the share of rows left empty, in whole per cent
        self.ok = True          # False once a problem was found in its row
        self.counted = False    # numbers its values 1, 2, 3: a sequence, or a pattern that holds {n}
        self.source = None      # determined by, date part: the column of the same table it follows
        self.target = None      # reference: the key column referred to
        self.own = False        # reference: the key is the table's own

    def label(self):
        return "%s.%s" % (self.table.name, self.name)


class Table(object):
    def __init__(self, line, name):
        self.line = line
        self.name = name
        self.rows = None        # as the specification gives it
        self.rows_line = None
        self.count = None       # the rows made: rows, or rows scaled
        self.capped = False
        self.columns = []
        self.by_name = {}
        self.file = file_name(name)
        self.named = False      # True once its name was checked

    def keys(self):
        return [c for c in self.columns if c.role == "key"]


def words(text):
    return " ".join(text.split()).lower()


def file_name(table):
    """dummy-<table>.csv: letters, digits, _ and - are kept, every run of other characters is one hyphen."""
    out = []
    for c in table:
        if ("a" <= c <= "z") or ("A" <= c <= "Z") or ("0" <= c <= "9") or c == "_":
            out.append(c)
        elif out and out[-1] != "-":
            out.append("-")
    name = "".join(out).strip("-")
    return "dummy-%s.csv" % name if name else None


def moment(text):
    """(day number, seconds into the day, whether a time was written) of a date or a date and time, or None."""
    match = MOMENT.match(text)
    if not match:
        return None
    parts = [int(p) if p is not None else 0 for p in match.groups()]
    try:
        value = datetime.datetime(*parts)
    except ValueError:
        return None
    return value.toordinal(), value.hour * 3600 + value.minute * 60 + value.second, match.group(4) is not None


def day_text(day):
    return datetime.date.fromordinal(day).isoformat()


def moment_text(seconds):
    return (FIRST_MOMENT + datetime.timedelta(seconds=seconds)).isoformat(sep=" ")


def decimal_text(scaled, places):
    if places == 0:
        return str(scaled)
    whole, part = divmod(abs(scaled), 10 ** places)
    return "%s%d.%0*d" % ("-" if scaled < 0 else "", whole, places, part)


def typed(kind, text):
    """The value as it is written into a file of that type, or None when the text is not of the type."""
    if kind == "text":
        return text
    if kind == "whole number":
        return str(int(text)) if WHOLE.match(text) else None
    if kind == "number":
        return text if DECIMAL.match(text) else None
    if kind == "true/false":
        return text.lower() if text.lower() in ("true", "false") else None
    at = moment(text)
    if at is None:
        return None
    if kind == "date":
        return None if at[2] else day_text(at[0])
    return moment_text((at[0] - 1) * 86400 + at[1])


def pattern_parts(text):
    """The pattern as pieces: text, or the width of a number. None when it holds a brace that is not {n} or {n:04d}."""
    parts, at = [], 0
    for match in PLACE.finditer(text):
        parts.append(text[at:match.start()])
        parts.append(int(match.group(1) or 0))
        at = match.end()
    parts.append(text[at:])
    if any("{" in p or "}" in p for p in parts if not isinstance(p, int)):
        return None
    return parts


def render(parts, n):
    return "".join(str(n).zfill(p) if isinstance(p, int) else p for p in parts)


# ---------------------------------------------------------------- reading and checking the specification

def read_arguments(text, column, bad):
    rule = column.rule
    must, may = RULES[rule]
    found = {}
    for part in text.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            bad("argument '%s' is not written as name=value" % part)
            continue
        name, value = part.split("=", 1)
        name = words(name)
        if name not in must and name not in may:
            bad("rule '%s' has no argument '%s' (it takes: %s)" % (rule, name, ", ".join(must + may)))
        elif name in found:
            bad("argument '%s' is given twice" % name)
        else:
            found[name] = value.strip()
    for name in must:
        if not found.get(name):
            if rule == "one of":
                bad("rule 'one of' has no values: write them as values=A|B|C")
            else:
                bad("rule '%s' needs the argument %s=" % (rule, name))
    return found


def read_list(text, kind, bad, what):
    """The values of a list written A|B|C, each as its type writes it; None after a problem."""
    out = []
    for value in text.split("|"):
        value = value.strip()
        if not value:
            bad("%s holds an empty value (two | together, or one at an end)" % what)
            return None
        shaped = typed(kind, value)
        if shaped is None:
            bad("'%s' in %s is not of type %s" % (value, what, kind))
            return None
        if shaped in out:
            bad("'%s' is listed twice in %s" % (value, what))
            return None
        out.append(shaped)
    return out


def whole(text, bad, name, least=None):
    if not WHOLE.match(text) or (least is not None and int(text) < least):
        bad("%s=%s: it must be a whole number%s" % (name, text, "" if least is None else " of %d or more" % least))
        return None
    return int(text)


def prepare(c, bad):
    """Reads the arguments of one column's rule into the column. Looks at nothing outside its own row."""
    rule, a = c.rule, c.args
    if rule in RULE_TYPES and c.type not in RULE_TYPES[rule]:
        bad("rule '%s' cannot fill a column of type %s (it fills: %s)" % (rule, c.type, ", ".join(RULE_TYPES[rule])))
        return
    if rule == "sequence":
        c.counted = True
        c.step = whole(a.get("step", "1"), bad, "step", 1)
        c.parts = None
        if c.type == "date":
            at = moment(a.get("start", ""))
            if at is None or at[2]:
                bad("a sequence of dates needs start=YYYY-MM-DD")
            else:
                c.start = at[0]
        else:
            c.start = whole(a.get("start", "1"), bad, "start")
        if "pattern" in a:
            if c.type != "text":
                bad("pattern= is for a sequence of type text")
            else:
                c.parts = pattern_parts(a["pattern"])
                if c.parts is None:
                    bad("in a pattern only {n} and {n:04d} may stand in braces")
                elif len(c.parts) == 1:
                    bad("the pattern of a sequence must hold {n} (or {n:04d})")
    elif rule == "one of":
        c.values = read_list(a["values"], c.type, bad, "values")
        c.weights = None
        if "weights" in a and c.values is not None:
            weights = [w.strip() for w in a["weights"].split("|")]
            if len(weights) != len(c.values):
                bad("there are %d values and %d weights" % (len(c.values), len(weights)))
            elif not all(WHOLE.match(w) and int(w) >= 1 for w in weights):
                bad("every weight must be a whole number of 1 or more")
            else:
                c.weights = [int(w) for w in weights]
    elif rule == "whole number":
        c.low, c.high = whole(a["min"], bad, "min"), whole(a["max"], bad, "max")
        if c.ok and c.low > c.high:
            bad("bad range: min=%d is above max=%d" % (c.low, c.high))
    elif rule == "decimal":
        c.places = whole(a.get("places", "2"), bad, "places", 0)
        if c.places is not None and c.places > 10:
            bad("places=%d: at most 10" % c.places)
        if not c.ok:
            return
        ends = []
        for name in ("min", "max"):
            if not DECIMAL.match(a[name]):
                bad("%s=%s: it must be a number, written like 12 or 12.50" % (name, a[name]))
                continue
            scaled = decimal.Decimal(a[name]).scaleb(c.places)
            if scaled != scaled.to_integral_value():
                bad("%s=%s has more decimal places than places=%d" % (name, a[name], c.places))
                continue
            ends.append(int(scaled))
        if len(ends) == 2:
            c.low, c.high = ends
            if c.low > c.high:
                bad("bad range: min=%s is above max=%s" % (a["min"], a["max"]))
    elif rule in ("date", "date and time"):
        ends = []
        for name in ("from", "to"):
            at = moment(a[name])
            if at is None or (rule == "date" and at[2]):
                bad("%s=%s: it must be written %s" % (name, a[name], "YYYY-MM-DD" if rule == "date"
                                                    else "YYYY-MM-DD HH:MM:SS (or YYYY-MM-DD)"))
            else:
                ends.append(at[0] if rule == "date" else (at[0] - 1) * 86400 + at[1])
        if len(ends) == 2:
            c.low, c.high = ends
            if c.low > c.high:
                bad("the %s range is the wrong way round: from=%s is after to=%s" % (rule, a["from"], a["to"]))
    elif rule == "pattern":
        c.parts = pattern_parts(a["text"])
        if c.parts is None:
            bad("in a pattern only {n} and {n:04d} may stand in braces")
        else:
            c.counted = len(c.parts) > 1
    elif rule == "constant":
        c.value = typed(c.type, a["value"])
        if c.value is None:
            bad("value=%s is not of type %s" % (a["value"], c.type))
    elif rule == "determined by":
        c.values, c.map = None, None
        if ("values" in a) == ("map" in a):
            bad("rule 'determined by' needs either values=A|B|C or map=child>parent|child>parent, and not both")
        elif "values" in a:
            c.values = read_list(a["values"], c.type, bad, "values")
        else:
            c.map = []
            for pair in a["map"].split("|"):
                if ">" not in pair:
                    bad("'%s' in map is not written child>parent" % pair.strip())
                    return
                child, parent = [p.strip() for p in pair.split(">", 1)]
                shaped = typed(c.type, parent)
                if not child or shaped is None or not parent:
                    bad("'%s' in map: %s" % (pair.strip(), "a side is empty" if not child or not parent
                                              else "'%s' is not of type %s" % (parent, c.type)))
                    return
                c.map.append((child, shaped))
    elif rule == "date part":
        c.part = words(a["part"])
        if c.part not in PARTS:
            bad("unknown part '%s' (the parts: %s)" % (a["part"], ", ".join(PART_NAMES)))
        elif c.type not in PARTS[c.part]:
            bad("part '%s' cannot fill a column of type %s (it fills: %s)" % (c.part, c.type, ", ".join(PARTS[c.part])))
    elif rule == "reference":
        c.spread = words(a.get("spread", "even"))
        if c.spread not in SPREADS:
            bad("unknown spread '%s' (the spreads: %s)" % (a.get("spread"), ", ".join(SPREADS)))


def parse(text):
    """The tables of a specification in its order, and every problem found: [(line number, what is wrong)]."""
    problems = []
    tables = {}
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not (lines[0].startswith("#") and "invented" in lines[0].lower()):
        problems.append((1, FIRST_LINE))
    header = False
    for number, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            cells = [cell.strip() for cell in next(csv.reader([line], strict=True))]
        except csv.Error:
            problems.append((number, "this line is not CSV: a double quote is opened and not closed, or stands "
                                     "inside a value without being doubled"))
            continue
        if not header:
            header = True
            if [cell.lower() for cell in cells] != HEADER:
                problems.append((number, "the header must be exactly: %s" % ",".join(HEADER)))
                return [], problems
            continue
        if len(cells) > len(HEADER) or len(cells) < 6:
            problems.append((number, "this row has %d cells and the header has %d: a value that holds a comma must "
                                     "stand in double quotes" % (len(cells), len(HEADER))))
            if len(cells) > len(HEADER) and cells[0] and cells[2]:
                # the column is kept, unread, so that what refers to it is not reported as well
                table = tables.setdefault(cells[0], Table(number, cells[0]))
                if cells[2] not in table.by_name:
                    unread = Column(number, table, cells[2])
                    unread.ok = False
                    table.columns.append(unread)
                    table.by_name[cells[2]] = unread
            continue
        cells += [""] * (len(HEADER) - len(cells))
        read_row(number, cells, tables, problems)
    if not header:
        problems.append((len(lines), "the specification has no header and no rows"))
    elif not tables and not any(n > 1 for n, _ in problems):
        problems.append((len(lines), "the specification has no rows: one row is needed for every column of every table"))
    tables = list(tables.values())
    across(tables, problems)
    return tables, sorted(problems, key=lambda p: p[0])


def read_row(number, cells, tables, problems):
    table_name, rows, name, kind, role, rule, arguments, empty = cells[:8]

    def bad(what, column=None):
        problems.append((number, "%s: %s" % (column.label(), what) if column else what))

    if not table_name or not name:
        bad("the table and the column must both be named")
        return
    table = tables.get(table_name)
    if table is None:
        table = tables[table_name] = Table(number, table_name)
    if not table.named:
        table.named = True
        if table.file is None:
            bad("the name of table '%s' holds no letter or digit, so no file can be named after it" % table_name)
        for other in tables.values():
            if other is not table and other.file and table.file and other.file.lower() == table.file.lower():
                bad("tables '%s' and '%s' (line %d) would both be written to %s"
                    % (table_name, other.name, other.line, table.file))
    if not re.match(r"\d+\Z", rows) or int(rows) < 1:
        bad("the row count of table '%s' is '%s': it must be a whole number above 0" % (table_name, rows))
    elif int(rows) > MAX_ROWS:
        bad("the row count of table '%s' is %s: at most %d" % (table_name, rows, MAX_ROWS))
    elif table.rows is None:
        table.rows, table.rows_line = int(rows), number
    elif table.rows != int(rows):
        bad("the row count of table '%s' is %s here and %d on line %d: it must be the same on every row of the table"
            % (table_name, rows, table.rows, table.rows_line))
    if name in table.by_name:
        bad("duplicate column: '%s' of table '%s' is already on line %d" % (name, table_name, table.by_name[name].line))
        return
    c = Column(number, table, name)
    table.columns.append(c)
    table.by_name[name] = c

    def wrong(what):
        c.ok = False
        bad(what, c)

    c.type, c.role, c.rule = words(kind), words(role), words(rule)
    if c.type not in TYPES:
        wrong("unknown type '%s' (the types: %s)" % (kind, ", ".join(TYPES)))
    if c.role not in ROLES:
        wrong("unknown role '%s' (the roles: %s)" % (role, ", ".join(ROLES)))
    if c.rule not in RULES:
        wrong("unknown rule '%s' (the rules: %s)" % (rule, ", ".join(RULE_NAMES)))
    if empty:
        match = re.match(r"(\d+)\s*%\Z", empty)
        if not match or not 1 <= int(match.group(1)) <= 99:
            wrong("empty is '%s': leave it empty for a column that is never empty, or write a share from 1%% to 99%%"
                  % empty)
        else:
            c.empty = int(match.group(1))
    if c.rule in RULES:
        c.args = read_arguments(arguments, c, wrong)
    if not c.ok:
        return
    if c.role == "key" and c.empty:
        wrong("a key is never empty: leave the cell 'empty' empty")
    if c.role == "key" and c.rule in ("determined by", "date part"):
        wrong("a key cannot have the rule '%s'" % c.rule)
    if c.role == "reference" and c.rule != "reference":
        wrong("the role is reference, so the rule must be reference (with to=table.column), not '%s'" % c.rule)
    if c.rule == "reference" and c.role not in ("reference", "key"):
        wrong("the rule is reference, so the role must be reference (or key, for a key that is also a reference), not %s"
              % c.role)
    if c.role == "measure" and c.type not in ("whole number", "number"):
        wrong("a measure is of type whole number or number, not %s" % c.type)
    if c.rule in ("determined by", "date part") and c.empty:
        wrong("a column with the rule '%s' is empty exactly where the column it follows is empty: leave the cell "
              "'empty' empty" % c.rule)
    if c.ok:
        prepare(c, wrong)


def find_target(tables, text):
    """The column a reference names as table.column, or the reason there is none."""
    by_name = dict((t.name, t) for t in tables)
    cuts = [(text[:i].strip(), text[i + 1:].strip()) for i, ch in enumerate(text) if ch == "."]
    if not cuts:
        return None, "to=%s is not written table.column" % text
    hits = [by_name[t].by_name[c] for t, c in cuts if t in by_name and c in by_name[t].by_name]
    if len(hits) == 1:
        return hits[0], None
    if hits:
        return None, "to=%s can be read as more than one table and column" % text
    for t, c in cuts:
        if t in by_name:
            return None, "it refers to '%s', and table '%s' has no column '%s' in the specification" % (text, t, c)
    close = [n for n in by_name if n.lower() == cuts[-1][0].lower()]
    return None, "it refers to '%s', and the specification has no table '%s'%s" % (
        text, cuts[-1][0], " (there is a table '%s': names must match letter for letter)" % close[0] if close else "")


def domain(c):
    """The values a column can take, when its rule lists them: used to give every one a parent."""
    if not c.ok:
        return None
    if c.rule == "one of":
        return c.values
    if c.rule == "constant":
        return [c.value]
    if c.rule == "determined by":
        out = []
        for value in (c.values if c.values is not None else [parent for _, parent in c.map]):
            if value not in out:
                out.append(value)
        return out
    return None


def across(tables, problems):
    """The checks that need more than one row: what a column follows or refers to, keys, the order of tables."""
    def bad(c, what):
        c.ok = False
        problems.append((c.line, "%s: %s" % (c.label(), what)))

    for t in tables:
        for c in t.columns:
            if not c.ok:
                continue
            if c.rule in ("determined by", "date part"):
                source = t.by_name.get(c.args["column"])
                if source is None:
                    bad(c, "it follows column '%s', and table '%s' has no such column" % (c.args["column"], t.name))
                elif not source.ok:
                    c.ok = False
                elif source is c:
                    bad(c, "it cannot follow itself")
                elif c.rule == "date part" and source.type not in ("date", "date and time"):
                    bad(c, "a date part is taken from a column of type date or date and time, and '%s' is of type %s"
                        % (source.name, source.type))
                else:
                    c.source = source
            elif c.rule == "reference":
                target, why = find_target(tables, c.args["to"])
                if target is None:
                    bad(c, why)
                    continue
                keys = target.table.keys()
                if not target.ok:
                    c.ok = False
                elif target.role != "key":
                    bad(c, "it refers to '%s', which is not a key (its role is %s)" % (target.label(), target.role))
                elif len(keys) > 1:
                    bad(c, "it refers to '%s', which is one part of a key of %d columns: a reference needs a table "
                           "whose key is one column" % (target.label(), len(keys)))
                elif target.type != c.type:
                    bad(c, "its type is %s and the key it refers to, '%s', is of type %s"
                        % (c.type, target.label(), target.type))
                elif target.table is t and c.role == "key":
                    bad(c, "a key cannot refer to its own table")
                elif target.table is t and "spread" in c.args:
                    bad(c, "spread= does not apply to a reference to the table's own key")
                else:
                    c.target, c.own = target, target.table is t
    for t in tables:
        for c in t.columns:
            if c.ok and c.rule == "determined by" and c.source is not None and c.map is not None:
                listed = domain(c.source)
                if listed is None:
                    bad(c, "map= needs the values of '%s' to be listed (rule one of, constant or determined by); "
                           "use values= to have parents given out by the tool" % c.source.name)
                    continue
                children = []
                for child, _ in c.map:
                    shaped = typed(c.source.type, child)
                    if shaped not in listed:
                        bad(c, "map names '%s', which is not a value of '%s'" % (child, c.source.name))
                    elif shaped in children:
                        bad(c, "map gives '%s' two parents" % child)
                    children.append(shaped)
                missing = [v for v in listed if v not in children]
                if missing and c.ok:
                    bad(c, "map gives no parent for: %s" % ", ".join(missing))
                c.map = [(typed(c.source.type, child), parent) for child, parent in c.map]
        looped = [c for c in t.columns if c.source is not None and follows_itself(c)]
        for c in looped:
            bad(c, "it follows columns that follow it: %s" % ", ".join(x.name for x in looped))
    circle = circle_of(tables)
    if circle:
        lines = [c for t in circle for c in t.columns if c.target is not None and c.target.table in circle and not c.own]
        problems.append((min(c.line for c in lines), "tables refer to each other in a circle, so none can be filled "
                         "first: %s (the references are on lines %s)"
                         % (", ".join(t.name for t in circle), ", ".join(str(c.line) for c in lines))))
    for t in tables:
        keys = t.keys()
        if t.rows is None or not keys or not all(c.ok for c in t.columns):
            continue
        most = capacity(t, lambda other: other.rows)
        if most is not None and most < t.rows:
            problems.append((keys[0].line, "the key of table '%s' (%s) can give %d distinct value%s and the table has "
                             "%d rows" % (t.name, ", ".join(c.name for c in keys), most, "" if most == 1 else "s",
                                          t.rows)))
        problems.extend(past_the_end(t, t.rows))


def follows_itself(c):
    seen, at = [], c.source
    while at is not None and at not in seen:
        if at is c:
            return True
        seen.append(at)
        at = at.source
    return False


def parents(t):
    return [c.target.table for c in t.columns if c.target is not None and not c.own]


def circle_of(tables):
    """The tables that refer to each other in a circle (a table's reference to its own key is not one)."""
    left = list(tables)
    changed = True
    while changed:
        changed = False
        for t in list(left):
            if not any(p in left for p in parents(t)) or not any(t in parents(o) for o in left):
                left.remove(t)
                changed = True
    return left


def in_order(tables):
    """Referenced tables first; among tables that are ready, the order of the specification."""
    done, left = [], list(tables)
    while left:
        ready = [t for t in left if all(p in done for p in parents(t))]
        done.append(ready[0])
        left.remove(ready[0])
    return done


def choices(c, rows_of):
    """How many distinct values a key column can give; None when there is no end to them."""
    if c.rule == "sequence":
        return (LAST_DAY - c.start) // c.step + 1 if c.type == "date" else None
    if c.rule == "pattern":
        return None if c.counted else 1
    if c.rule == "one of":
        return len(c.values)
    if c.rule == "constant":
        return 1
    if c.rule == "reference":
        return rows_of(c.target.table)
    return c.high - c.low + 1


def capacity(t, rows_of):
    """How many rows the key of a table allows; None when any number. rows_of gives the rows of another table."""
    keys = t.keys()
    if not keys:
        return None
    if any(c.counted for c in keys):
        ends = [choices(c, rows_of) for c in keys if c.counted]
        ends = [e for e in ends if e is not None]
        return min(ends) if ends else None
    most = 1
    for c in keys:
        size = choices(c, rows_of)
        if size is None:
            return None
        most *= size
    return most


def past_the_end(t, rows):
    """A sequence of dates that runs past the last date there is."""
    out = []
    for c in t.columns:
        if c.ok and c.rule == "sequence" and c.type == "date" and c.role != "key":
            if c.start + c.step * (rows - 1) > LAST_DAY:
                out.append((c.line, "%s: a sequence of %d dates from %s runs past the year 9999"
                            % (c.label(), rows, day_text(c.start))))
    return out


def scale_rows(tables, scale):
    """Sets the rows to make for every table. With a scale, a key that cannot give so many holds its table back."""
    problems = []
    for t in in_order(tables):
        wanted = t.rows if scale is None else max(1, int(t.rows * scale))
        most = capacity(t, lambda other: other.count)
        t.count = wanted if most is None else min(wanted, most)
        t.capped = t.count < wanted
        if t.count > MAX_ROWS:
            problems.append((t.rows_line, "table '%s' would get %d rows: at most %d" % (t.name, t.count, MAX_ROWS)))
        problems.extend(past_the_end(t, t.count))
    return problems


# ---------------------------------------------------------------- making the values

def seeded(table, column):
    """The random numbers of one column: the seed is made from the two names, so it is the same everywhere."""
    digest = hashlib.sha256(("dummy-data\0%s\0%s" % (table, column)).encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def distinct(rng, size, count):
    """count different whole numbers below size."""
    if count * 3 >= size:
        every = list(range(size))
        rng.shuffle(every)
        return every[:count]
    seen, out = set(), []
    while len(out) < count:
        n = rng.randrange(size)
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def weighted(rng, values, weights, count):
    totals, total = [], 0
    for w in weights:
        total += w
        totals.append(total)
    return [values[bisect.bisect_right(totals, rng.randrange(total))] for _ in range(count)]


def spread_out(rng, values, weights, count):
    """count values, every one of them at least once where count allows, the rest by weight; in random order."""
    if weights is None:
        weights = [1] * len(values)
    out = (list(values) if count >= len(values) else [])
    out += weighted(rng, values, weights, count - len(out))
    rng.shuffle(out)
    return out


def chosen(c, at, made):
    """Value number 'at' of the values a key column can take (see choices)."""
    if c.rule == "one of":
        return c.values[at]
    if c.rule == "constant":
        return c.value
    if c.rule == "pattern":
        return render(c.parts, 1)
    if c.rule == "reference":
        return made[c.target.label()][at]
    return ranged(c, c.low + at)


def ranged(c, n):
    if c.rule == "decimal":
        return decimal_text(n, c.places)
    if c.rule == "date":
        return day_text(n)
    if c.rule == "date and time":
        return moment_text(n)
    return str(n)


def values_of(c, count, rng, made):
    """count values of a column by its rule; a rule that numbers its values numbers them 1 to count."""
    rule = c.rule
    if rule == "sequence":
        numbers = range(c.start, c.start + c.step * count, c.step)
        if c.type == "date":
            return [day_text(n) for n in numbers]
        if c.parts is not None:
            return [render(c.parts, n) for n in numbers]
        return [str(n) for n in numbers]
    if rule == "pattern":
        return [render(c.parts, n) for n in range(1, count + 1)]
    if rule == "constant":
        return [c.value] * count
    if rule == "one of":
        return spread_out(rng, c.values, c.weights, count)
    if rule == "reference":
        keys = made[c.target.label()]
        if c.spread == "even":
            out = keys * (count // len(keys))
            rest = list(keys)
            rng.shuffle(rest)
            out += rest[:count - len(out)]
            rng.shuffle(out)
            return out
        if c.spread == "random":
            return spread_out(rng, keys, None, count)
        order = list(keys)
        rng.shuffle(order)
        return spread_out(rng, order, [max(1, len(order) // (rank + 1)) for rank in range(len(order))], count)
    low, width = c.low, c.high - c.low + 1
    return [ranged(c, low + rng.randrange(width)) for _ in range(count)]


def date_part(part, text):
    year, month, day = int(text[0:4]), int(text[5:7]), int(text[8:10])
    if part == "year":
        return str(year)
    if part == "quarter":
        return str((month + 2) // 3)
    if part == "month":
        return str(month)
    if part == "day":
        return str(day)
    if part == "month name":
        return MONTHS[month - 1]
    if part == "year-month":
        return "%04d-%02d" % (year, month)
    if part == "year-quarter":
        return "%04d-Q%d" % (year, (month + 2) // 3)
    weekday = datetime.date(year, month, day).isoweekday()
    return str(weekday) if part == "weekday" else WEEKDAYS[weekday - 1]


def followed(c, rng, source):
    """The values of a column that follows another: the same value of that column always gives the same value here."""
    if c.rule == "date part":
        return [date_part(c.part, value) if value else "" for value in source]
    if c.map is not None:
        parent = dict(c.map)
    else:
        children = domain(c.source)
        if children is None:
            children = list(dict.fromkeys(value for value in source if value))
        given = (c.values * (len(children) // len(c.values) + 1))[:len(children)]
        rng.shuffle(given)
        parent = dict(zip(children, given))
    return [parent.get(value, "") if value else "" for value in source]


def make_table(t, made):
    """The columns of one table, as lists of text in the order of the specification. made: 'table.column' -> values."""
    rows = t.count
    keys = t.keys()
    if keys and not any(c.counted for c in keys):
        sizes = [choices(c, lambda other: other.count) for c in keys]
        total = 1
        for size in sizes:
            total *= size
        picked = sorted(distinct(seeded(t.name, "\0key"), total, rows))
        for c in keys:
            made[c.label()] = []
        for at in picked:
            for c, size in zip(reversed(keys), reversed(sizes)):
                at, digit = divmod(at, size)
                made[c.label()].append(chosen(c, digit, made))
    else:
        for c in keys:
            made[c.label()] = values_of(c, rows, seeded(t.name, c.name), made)
    left = [c for c in t.columns if c.role != "key"]
    while left:
        c = [x for x in left if x.source is None or x.source.label() in made][0]
        left.remove(c)
        rng = seeded(t.name, c.name)
        if c.source is not None:
            made[c.label()] = followed(c, rng, made[c.source.label()])
            continue
        gaps = 0
        if c.empty and rows > 1:
            gaps = min(max(rows * c.empty // 100, 1), rows - 1)
        holes = set(distinct(rng, rows, gaps)) if gaps else ()
        if c.own:
            own = made[c.target.label()]
            values = [""] + [own[rng.randrange(at)] for at in range(1, rows)]
            made[c.label()] = ["" if at in holes else value for at, value in enumerate(values)]
        elif gaps:
            values = iter(values_of(c, rows - gaps, rng, made))
            made[c.label()] = ["" if at in holes else next(values) for at in range(rows)]
        else:
            made[c.label()] = values_of(c, rows, rng, made)
    return [made[c.label()] for c in t.columns]


def generate(tables):
    """Every table's columns: {table name: [values of column 1, values of column 2, ...]}; referenced tables first."""
    made, data = {}, {}
    for t in in_order(tables):
        data[t.name] = make_table(t, made)
    return data


# ---------------------------------------------------------------- checking what was made

def check(tables, data):
    """What is wrong with the data made, as a list of lines; empty when it holds together."""
    out = []
    column = dict((c.label(), data[t.name][at]) for t in tables for at, c in enumerate(t.columns))
    for t in tables:
        rows = len(data[t.name][0]) if data[t.name] else 0
        if rows == 0:
            out.append("table '%s' is empty" % t.name)
            continue
        keys = t.keys()
        if keys:
            seen = {}
            for at, key in enumerate(zip(*[column[c.label()] for c in keys])):
                if key in seen:
                    out.append("the key of table '%s' (%s) repeats: %s in rows %d and %d"
                               % (t.name, ", ".join(c.name for c in keys), " / ".join(key), seen[key] + 1, at + 1))
                    break
                seen[key] = at
        for c in t.columns:
            values = column[c.label()]
            if not c.empty and not c.own and "" in values and (c.source is None or c.role == "key"):
                out.append("%s is never to be empty and is empty in row %d" % (c.label(), values.index("") + 1))
            if c.target is not None:
                known = set(column[c.target.label()])
                lost = [(at, v) for at, v in enumerate(values) if v and v not in known]
                if lost:
                    out.append("%s refers to %s and %d of its values are not there: first '%s' in row %d"
                               % (c.label(), c.target.label(), len(lost), lost[0][1], lost[0][0] + 1))
            if c.source is not None:
                parent = {}
                for at, (child, value) in enumerate(zip(column[c.source.label()], values)):
                    if not child:
                        continue
                    if not value:
                        out.append("the hierarchy %s -> %s has an orphan: '%s' in row %d has no value of %s"
                                   % (c.source.name, c.label(), child, at + 1, c.name))
                        break
                    if parent.setdefault(child, value) != value:
                        out.append("the hierarchy %s -> %s does not roll up: '%s' has both '%s' and '%s' (row %d)"
                                   % (c.source.name, c.label(), child, parent[child], value, at + 1))
                        break
    return out


# ---------------------------------------------------------------- the command

def spec_folder(paths, area):
    """The dummy-data folder of a subject area, given by its name or by the name of its folder."""
    areas = os.path.join(paths.artifacts, "subject-areas")
    names = [folder_name(area)]
    if area not in (".", "..") and not any(c in area for c in "/\\:") and area not in names:
        names.insert(0, area)
    for name in names:
        folder = os.path.join(areas, name, "code", "dummy-data")
        if os.path.isfile(os.path.join(folder, "spec.csv")):
            return folder
    raise Stop("there is no specification for '%s': it must be at %s (the skill that creates dummy data writes it; "
               "its format is in docs/dummy-data-spec.md)"
               % (area, os.path.join(areas, folder_name(area), "code", "dummy-data", "spec.csv")))


def write_table(path, t, columns):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow([c.name for c in t.columns])
        writer.writerows(zip(*columns))


def command_dummy_data(argv):
    argv = list(argv)
    if take_flag(argv, "--help") or take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = Paths.take(argv)
    area = take_option(argv, "--area")
    scale_text = take_option(argv, "--rows-scale")
    if argv:
        raise Stop("dummy-data takes no other argument: %s" % " ".join(argv))
    if not area:
        raise Stop("dummy-data needs --area \"<subject area>\"")
    scale = None
    if scale_text is not None:
        if not re.match(r"\d+(\.\d+)?\Z", scale_text) or decimal.Decimal(scale_text) <= 0:
            raise Stop("--rows-scale is a number above 0, for example 10 or 0.5, not '%s'" % scale_text)
        scale = decimal.Decimal(scale_text)
    folder = spec_folder(paths, area)
    spec = os.path.join(folder, "spec.csv")
    with open(spec, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Stop("%s is not UTF-8 text" % spec)
    tables, problems = parse(text)
    if not problems:
        problems = sorted(scale_rows(tables, scale), key=lambda p: p[0])
    if problems:
        print("error: %s has %d problem%s; nothing was written" % (spec, len(problems), "" if len(problems) == 1 else "s"),
              file=sys.stderr)
        for line, what in problems:
            print("line %d: %s" % (line, what), file=sys.stderr)
        return 2
    data = generate(tables)
    failures = check(tables, data)
    if failures:
        print("the data made from %s failed %d check%s; nothing was written, and files from an earlier run were left "
              "as they were" % (spec, len(failures), "" if len(failures) == 1 else "s"))
        for failure in failures:
            print("failed: %s" % failure)
        return 3
    print("specification: %s" % spec)
    width = max(len(t.file) for t in tables)
    for t in tables:
        write_table(os.path.join(folder, t.file), t, data[t.name])
        print("%s  %d rows, %d columns%s" % (t.file.ljust(width), t.count, len(t.columns),
                                             "  (its key gives no more)" if t.capped else ""))
    written = set(t.file for t in tables)
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if name.startswith("dummy-") and name.endswith(".csv") and name not in written and os.path.isfile(path):
            os.remove(path)
            print("removed: %s (its table is no longer in the specification)" % name)
    print("tables: %d, with %d rows%s" % (len(tables), sum(t.count for t in tables),
                                          "" if scale is None else " (row counts times %s)" % scale_text))
    print("checked: every key unique, every reference resolves, every hierarchy rolls up, no table empty")
    print(LABEL)
    return 0
