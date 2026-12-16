"""build-model: the view scripts, the Power BI semantic model (a PBIP project in TMDL) and the deployment
checklist of one subject area, generated from its reviewed shared design (stories 8.3, 8.4 and 8.6;
FR-38, FR-39, FR-41; Architecture AD-33, AD-35).

    python tools/kb.py build-model --area "<subject area>"

Reads artifacts/subject-areas/<area-folder>/to-be-model.spec.json, the build spec the agent writes from the
reviewed design, only after check-spec passes it against to-be-model.md (kb_spec.py); the gold-names.csv
beside it, and the "Build settings" of custom_instructions/semantic-layer.md. Writes, under
artifacts/subject-areas/<area-folder>/build/, replacing what an earlier run wrote there:

    views/<view>.sql                         one CREATE VIEW per T item that is not a shared view (a view of
                                             artifacts/shared-views/ has its own script there, written and proven
                                             first; the model check reports one that does not follow the build
                                             settings, view-settings)
    model/<Area>.SemanticModel/              the semantic model: definition.pbism, .platform and
                                             definition/ (database, model, expressions, relationships,
                                             tables/<table>.tmdl, roles/<role>.tmdl)
    model/<Area>.Report/, model/<Area>.pbip  an empty report, so that Power BI Desktop opens the model
    placeholders.csv                         every value the design or the settings leave open
    model-check.csv                          every break of the practices the tool checks
    DEPLOY.md                                the deployment checklist

It reasons about nothing: every name, type, expression and filter comes from the checked spec, the gold names
from gold-names.csv, the platform from the settings. A value missing there is written as a marked
placeholder <<...>> and listed. Where the design states nothing (a column's sort-by column, display folder,
summarise or visibility) it writes nothing, and Power BI's default holds; the practices it checks are findings,
never applied (Story 10.10). The same inputs always give the same bytes (no clock is read). It needs no
Knowledge Base and names no table or column of one.
"""
import csv
import hashlib
import json
import os
import re
import shutil

import kb_gold
import kb_spec
import kb_store
import kb_views
from kb_store import Stop

DESIGN = "to-be-model.md"
RULES = os.path.join("custom_instructions", "semantic-layer.md")
OUT = "build"
STATUS_REVIEWED = "Status: reviewed"

HELP = """usage: python tools/kb.py build-model --area "<subject area>" [--partial] [--artifacts <folder>] [--rules <file>]

Generates the semantic layer of one subject area from the build spec of its reviewed shared design
(to-be-model.spec.json, written by the agent; check-spec must pass it): one view script per
reporting view, the Power BI semantic model as a PBIP project (TMDL files), and the deployment checklist,
in artifacts/subject-areas/<area-folder>/build/. Gold names come from gold-names.csv beside the design;
the platform from the "Build settings" of custom_instructions/semantic-layer.md.

A value that is not known yet is written as a marked placeholder <<...>> and listed in
build/placeholders.csv; the tool's checks of the Power BI practices are in build/model-check.csv.
Exit codes: 0 built, nothing open; 3 built, with placeholders or findings; 2 not built (no design, the
design not reviewed, no spec, or a spec check-spec does not pass: see to-be-model.spec.check.csv).

  --area <name>          the subject area, by its exact name
  --partial              build the part of the model the spec holds so far (one story of a MEPIC at a time):
                         the design's items not in the spec yet are still to do, listed in build/to-do.csv,
                         and the build is not complete until a build without --partial passes
  --artifacts <folder>   the artifacts folder (default: artifacts)
  --rules <file>         the team's rules (default: custom_instructions/semantic-layer.md)"""

COLUMN_ID = re.compile(r"\bT\d{2}\.C\d{2}\b")
DAX_REF = re.compile(r"(?:'((?:[^']|'')+)'|([A-Za-z_][A-Za-z0-9_]*))?\[([^\]]+)\]")
NOT_SET = "not set yet"

SETTINGS = {
    "sql": "SQL of the view scripts",
    "view_schema": "Schema of the reporting views",
    "gold_schema": "Schema of gold",
    "storage": "Storage mode",
    "server": "Server",
    "database": "Database",
}


# ---------------------------------------------------------------------------------------------- reading

class Column:
    def __init__(self, ident, name, type_text, comes_from, gold_cell):
        self.ident = ident
        self.name = name                # the view column's name
        self.type_text = type_text
        self.comes_from = comes_from    # the cell, with its marker
        self.gold_cell = gold_cell
        self.model_name = name          # the name in the model: the field's model_name, else the view's
        self.listed = False             # the design gives a field row for it
        self.shown = True               # False: hidden; None: open in the design; True also when not listed
        self.open = None                # the question that leaves shown open
        self.sort_by = None             # a T column identifier
        self.folder = None
        self.summarize = None           # the design's word: none, sum, average ...
        self.many = False               # the many side of a relationship


class Table:
    def __init__(self, ident, name, line):
        self.ident = ident
        self.name = name                # the view's name
        self.line = line
        self.columns = []
        self.query = None               # the OBIEE query text, when the table is defined by a query
        self.filter = None
        self.used = None


class ModelTable:
    def __init__(self, name, line):
        self.name = name
        self.line = line
        self.reads = None               # a T identifier
        self.reads_text = ""
        self.date_table = False
        self.date_key = None            # the T column the date table is marked on
        self.fields = {}                # T column identifier -> the spec's field entry
        self.measures = []
        self.hierarchies = []


class Measure:
    def __init__(self, ident, name, line):
        self.ident = ident
        self.name = name
        self.line = line
        self.home = None
        self.dax = None
        self.dax_none = None
        self.format = None
        self.folder = None
        self.description = None
        self.used = None


class Relationship:
    def __init__(self, ident, cells):
        self.ident = ident
        self.cells = cells


class Hierarchy:
    def __init__(self, ident, name, line):
        self.ident = ident
        self.name = name
        self.line = line
        self.levels = []                # (level name, T column identifier)
        self.used = None


class Rule:
    def __init__(self, ident, name, line):
        self.ident = ident
        self.name = name
        self.line = line
        self.role = ""
        self.dax = None
        self.dax_none = None
        self.used = None


class Design:
    def __init__(self):
        self.status = ""
        self.opening = {}
        self.tables = []
        self.model_tables = []
        self.measures = []
        self.relationships = []
        self.hierarchies = []
        self.rules = []


def ordered(entries):
    """Entries in the order of their item identifiers, so that the order of the spec (or of the design's rows)
    never changes the files."""
    return sorted(entries or [], key=lambda entry: entry.get("item", ""))


def design_from_spec(spec, gold_rows):
    """The design as the generator uses it, from a build spec that check-spec passed (AD-35)."""
    design = Design()
    design.status = spec.get("design_status", "")
    design.opening = {"subject area": spec.get("subject_area") or "", "storage mode": spec.get("storage_mode") or ""}
    design.storage_open = spec.get("storage_mode_open")
    by_table = {}
    for row in gold_rows:
        by_table.setdefault((row["obiee_table"], row["obiee_column"]), []).append(row)

    def gold_row(schema, table, column):
        rows = by_table.get((table, column), [])
        if schema:
            rows = [row for row in rows if row["obiee_schema"] == schema]
        return rows[0] if len(rows) == 1 else None

    for view in ordered(spec.get("views")):
        table = Table(view["item"], view["name"], 0)
        table.query = view.get("query")
        table.filter = view.get("filter")
        table.used = view.get("used_by_tab")
        table.obiee_table = view["obiee_table"]
        table.gold_row = gold_row(view.get("obiee_schema"), view["obiee_table"], "")
        table.shared = bool(view.get("shared"))
        table.joins = []
        for join in view.get("joins") or []:
            entry = dict(join)
            for side in ("left", "right"):
                entry[side + "_gold"] = gold_row(view.get("obiee_schema"), join[side + "_table"], join[side + "_column"])
                entry[side + "_table_gold"] = gold_row(view.get("obiee_schema"), join[side + "_table"], "")
            table.joins.append(entry)
        for column in ordered(view.get("columns")):
            own = column.get("obiee_table") or view["obiee_table"]
            col = Column(column["item"], column["name"], column["type"], "%s.%s" % (own, column["obiee_column"]), "")
            col.obiee_column = column["obiee_column"]
            col.obiee_table = own
            col.gold_row = gold_row(view.get("obiee_schema"), own, column["obiee_column"])
            col.gold_table = (gold_row(view.get("obiee_schema"), own, "") or {}).get("gold_table") or ""
            table.columns.append(col)
        design.tables.append(table)
    for entry in sorted(spec.get("model_tables") or [], key=lambda e: e.get("name", "")):
        model = ModelTable(entry["name"], 0)
        model.reads = entry.get("reads")
        model.reads_text = "none until %s is answered" % entry["open"] if entry.get("open") else ""
        model.date_table = bool(entry.get("date_table"))
        model.date_key = entry.get("date_key")
        for field in entry.get("fields") or []:
            model.fields[field["column"]] = field
        design.model_tables.append(model)
    for entry in ordered(spec.get("relationships")):
        design.relationships.append(Relationship(entry["item"], {
            "from": entry["from"], "to": entry["to"], "cardinality": entry.get("cardinality") or "missing",
            "direction": ("both because " + entry["reason"]) if entry.get("direction") == "both" and entry.get("reason")
            else (entry.get("direction") or "")}))
    for entry in ordered(spec.get("measures")):
        measure = Measure(entry["item"], entry["name"], 0)
        measure.used = entry.get("used_by_tab")
        measure.home = entry.get("home_table")
        measure.dax = entry.get("dax")
        measure.dax_none = "none until %s is answered." % entry["open"] if entry.get("open") else None
        measure.format = entry.get("format")
        measure.folder = entry.get("display_folder")
        measure.description = entry.get("description")
        design.measures.append(measure)
    for entry in ordered(spec.get("hierarchies")):
        hierarchy = Hierarchy(entry["item"], entry["name"], 0)
        hierarchy.levels = [(level["name"], level["column"]) for level in entry.get("levels") or []]
        hierarchy.open = entry.get("open")
        design.hierarchies.append(hierarchy)
    for entry in ordered(spec.get("roles")):
        rule = Rule(entry["item"], entry["name"], 0)
        rule.role = entry.get("obiee_role") or entry["name"]
        rule.dax = entry.get("filter")
        rule.table = entry.get("table")
        rule.dax_none = "none until %s is answered." % entry["open"] if entry.get("open") else None
        design.rules.append(rule)
    return design


def read_settings(path):
    """The build settings of the team's rules: key -> value, or None when not set; role name -> group."""
    settings = {key: None for key in SETTINGS}
    groups = {}
    if not os.path.isfile(path):
        return settings, groups, False
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    match = re.search(r"^## Build settings\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not match:
        return settings, groups, True
    for line in match.group(1).split("\n"):
        found = re.match(r"^- (.+?): (.*)$", line.strip())
        if not found:
            continue
        name, value = found.group(1).strip(), found.group(2).strip()
        if value.lower().startswith(NOT_SET):
            value = None
        if name.startswith("Role "):
            if value:
                groups[name[len("Role "):].strip()] = value
            continue
        for key, title in SETTINGS.items():
            if name == title:
                settings[key] = value
    return settings, groups, True


# ---------------------------------------------------------------------------------------------- the build

class Build:
    def __init__(self, area):
        self.area = area
        self.placeholders = []          # (item, what, written)
        self.findings = []              # (rule, item, object, detail)

    def hold(self, item, what):
        text = "<<%s>>" % what
        self.placeholders.append((item, what, text))
        return text

    def find(self, rule, item, obj, detail):
        self.findings.append((rule, item, obj, detail))


def tmdl_name(name):
    """A name as TMDL writes it: in single quotes unless it is a plain identifier."""
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        return name
    return "'%s'" % name.replace("'", "''")


def sql_name(name, dialect):
    if name.startswith("<<"):
        return name
    parts = name.split(".")
    if dialect:
        return ".".join("[%s]" % part.replace("]", "]]") for part in parts)
    return ".".join('"%s"' % part.replace('"', '""') for part in parts)


def data_type(type_text):
    """The TMDL data type of a type written in the design, or None."""
    text = type_text.lower().strip()
    for words, kind in ((("whole number", "int", "bigint", "smallint", "tinyint", "integer", "long"), "int64"),
                        (("date and time", "datetime", "timestamp", "datetime2"), "dateTime"),
                        (("date",), "dateTime"),
                        (("true/false", "bit", "boolean", "bool"), "boolean"),
                        (("number", "decimal", "numeric", "money", "double", "float", "real"), "decimal"),
                        (("text", "varchar", "nvarchar", "char", "nchar", "string"), "string")):
        for word in words:
            if text == word or text.startswith(word + ",") or text.startswith(word + "(") or text.startswith(word + " "):
                return "double" if kind == "decimal" and word in ("double", "float", "real") else kind
    return None


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def guid(*parts):
    digest = hashlib.md5("\n".join(parts).encode("utf-8")).hexdigest()
    return "%s-%s-%s-%s-%s" % (digest[:8], digest[8:12], digest[12:16], digest[16:20], digest[20:32])


def unquoted(name):
    return name.strip().strip('[]"`')


def script_settings(text, name):
    """What a view's script says of the build settings: the schema of its CREATE VIEW (None when it names none),
    and its '-- SQL:' line (None when it has none)."""
    code = "\n".join(line.split("--", 1)[0] for line in text.split("\n"))
    found = re.search(r"create\s+(?:or\s+(?:replace|alter)\s+)?view\s+([^\s(]+)", code, re.I)
    parts = [unquoted(part) for part in re.split(r"\.(?=[^.]*$)", found.group(1))] if found else []
    schema = parts[0] if len(parts) == 2 else None
    sql = re.search(r"^--\s*SQL:\s*(.+?)\s*$", text, re.M | re.I)
    return schema, sql.group(1) if sql else None


def same_sql(one, other):
    return re.sub(r"[\s\-]", "", (one or "").lower()) == re.sub(r"[\s\-]", "", (other or "").lower())


def check_shared_script(build, table, folder, settings):
    """A shared view's script (artifacts/shared-views/<view>/<view>.sql, written by write-a-view.md) follows the build
    settings: its CREATE VIEW in the schema of the reporting views, its '-- SQL:' line the SQL of the view scripts, and
    its test's view query reads the view in that schema (Story 10.10). A difference is a finding: the script is
    written again."""
    script = os.path.join(folder, table.name, table.name + ".sql")
    if not os.path.isfile(script):
        build.find("view-settings", table.ident, table.name, "the shared view has no script %s" % kb_views.shown(
            table.name, table.name + ".sql"))
        return
    with open(script, encoding="utf-8") as handle:
        schema, sql = script_settings(handle.read(), table.name)
    wanted = settings["view_schema"]
    problems = []
    if (schema or "").lower() != (wanted or "").lower():
        problems.append("its CREATE VIEW is in schema %s and the build settings say %s" % (
            schema or "(none)", wanted or "not set yet"))
    if settings["sql"] and not same_sql(sql, settings["sql"]):
        problems.append("its '-- SQL:' line says %s and the build settings say %s" % (sql or "nothing", settings["sql"]))
    test = os.path.join(folder, table.name, table.name + ".test.sql")
    if os.path.isfile(test):
        with open(test, encoding="utf-8") as handle:
            text = handle.read()
        view_part = text.split(kb_views.VIEW_LINE, 1)[1] if kb_views.VIEW_LINE in text else ""
        named = re.findall(r"\bfrom\s+([^\s;]*\b%s\b[^\s;]*)" % re.escape(table.name), view_part, re.I)
        for full in named:
            parts = [unquoted(part) for part in re.split(r"\.(?=[^.]*$)", full)]
            used = parts[0] if len(parts) == 2 else None
            if (used or "").lower() != (wanted or "").lower():
                problems.append("its test's view query reads %s" % full)
    if problems:
        build.find("view-settings", table.ident, table.name, "the script of the shared view does not follow the build "
                   "settings: %s. Write the script (and its test's view query) again with the settings, as "
                   "write-a-view.md says" % "; ".join(problems))


def view_scripts(build, design, gold, settings, out, shared_folder=None):
    dialect = (settings["sql"] or "").lower().replace(" ", "") in ("t-sql", "tsql", "transact-sql")
    view_schema = settings["view_schema"] or build.hold("settings", "schema of the reporting views: not set")
    written = {}
    for table in design.tables:
        if getattr(table, "shared", False):
            # A shared view (AD-38) has its own script, artifacts/shared-views/<name>/<name>.sql, deployed and proven
            # first; build-model writes none for it, and checks that it follows the build settings.
            if shared_folder:
                check_shared_script(build, table, shared_folder, settings)
            written[table.ident] = table.name
            continue
        lines = ["-- Generated by python tools/kb.py build-model from %s (%s). Do not edit: change the design."
                 % (DESIGN, design.status), "-- %s %s, used by a tab: %s." % (table.ident, table.name, table.used or "not said")]
        table_row = table.gold_row
        obiee = "%s (%s)" % (table_row["obiee_table"], table_row["obiee_schema"]) if table_row else \
            "%s (not found in gold-names.csv)" % table.obiee_table
        lines.append("-- Replaces the OBIEE database table %s." % obiee)
        if table.query is not None:
            lines.append("-- OBIEE defines this table by a query; the view over gold is written by hand from it:")
            lines += ["--   " + line for line in table.query.split("\n")]
            lines.append(build.hold(table.ident, "view %s over gold, to be written by hand from the OBIEE query" % table.name))
            write_text(os.path.join(out, "views", table.name + ".sql"), "\n".join(lines) + "\n")
            written[table.ident] = table.name
            continue
        gold_table = (table_row or {}).get("gold_table") or ""
        if gold_table and "." not in gold_table and settings["gold_schema"]:
            gold_table = settings["gold_schema"] + "." + gold_table
        if not gold_table:
            gold_table = build.hold(table.ident, "gold table missing: %s" % table.obiee_table)
        def full(name):
            return settings["gold_schema"] + "." + name if name and "." not in name and settings["gold_schema"] else name

        joined = {(table_row or {}).get("gold_table")}
        joins = []
        for join in getattr(table, "joins", []):
            right = (join["right_table_gold"] or {}).get("gold_table") or build.hold(
                table.ident, "gold table missing: %s" % join["right_table"])
            ends = []
            for side in ("left", "right"):
                row, owner_row = join[side + "_gold"], join[side + "_table_gold"]
                if row and owner_row and owner_row.get("gold_table") and row.get("gold_column"):
                    ends.append(sql_name(full(owner_row["gold_table"]) + "." + row["gold_column"], dialect))
                else:
                    ends.append(build.hold(table.ident, "gold name missing: %s.%s" % (join[side + "_table"], join[side + "_column"])))
            kind = join["kind"].lower()
            word = "LEFT JOIN" if "left" in kind else "RIGHT JOIN" if "right" in kind else "FULL JOIN" if "full" in kind \
                else "INNER JOIN"
            joins.append("%s %s ON %s = %s" % (word, sql_name(full(right), dialect) if not right.startswith("<<") else right,
                                              ends[0], ends[1]))
            joined.add((join["right_table_gold"] or {}).get("gold_table"))
        select = []
        for col in table.columns:
            row = col.gold_row
            source = (row or {}).get("gold_column") or ""
            if not source:
                source = build.hold(col.ident, "gold name missing: %s.%s" % (col.obiee_table, col.obiee_column))
            elif joins and col.gold_table:
                source = full(col.gold_table) + "." + source
            if col.gold_table and col.gold_table not in joined:
                build.hold(col.ident, "column read from another gold table (%s): join it by hand" % col.gold_table)
            select.append("    %s AS %s%s  -- %s, from %s" % (sql_name(source, dialect), sql_name(col.name, dialect),
                                                             "", col.ident, re.sub(r"\s*\[kb:[^\]]+\]", "", col.comes_from)))
        for at in range(len(select) - 1):
            head, comment = select[at].split("  -- ", 1)
            select[at] = head + ",  -- " + comment
        lines.append("CREATE VIEW %s AS" % sql_name(view_schema + "." + table.name, dialect))
        lines.append("SELECT")
        lines += select
        lines.append("FROM %s" % sql_name(gold_table, dialect))
        lines += joins
        if table.filter:
            lines.append("WHERE " + table.filter.replace("\n", "\n      "))
        lines[-1] += ";"
        if not table.columns:
            build.find("view-columns", table.ident, table.name, "the T item has no column rows")
        write_text(os.path.join(out, "views", table.name + ".sql"), "\n".join(lines) + "\n")
        written[table.ident] = table.name
    return written


def described(lines, indent, text):
    for part in (text or "").split("\n"):
        if part.strip():
            lines.append("%s/// %s" % (indent, part.strip()))


def model_files(build, design, settings, groups, folder):
    """The TMDL files of the semantic model under folder (<Area>.SemanticModel)."""
    by_table = {table.ident: table for table in design.tables}
    columns = {col.ident: (table, col) for table in design.tables for col in table.columns}
    owner = {}                                  # T identifier -> model table
    for model in design.model_tables:
        if model.reads is None:
            build.hold(model.name, "the view model table %s reads: %s" % (model.name, model.reads_text or "no Reads: line"))
            continue
        if model.reads not in by_table:
            build.find("unknown-item", model.name, model.reads, "Reads: names no T item of the design")
            continue
        owner[model.reads] = model
        for ident, field in model.fields.items():
            if ident in columns and columns[ident][0].ident == model.reads:
                col = columns[ident][1]
                col.listed = True
                col.model_name = field.get("model_name") or col.name
                col.shown = field.get("shown")
                col.open = field.get("open")
                col.sort_by = field.get("sort_by")
                col.folder = field.get("display_folder")
                col.summarize = field.get("summarize")
    for table in design.tables:
        if table.ident not in owner:
            build.find("table-not-in-model", table.ident, table.name, "no model table reads this view")
    names = {}
    for model in design.model_tables:
        seen = {}
        if model.reads in by_table:
            for col in by_table[model.reads].columns:
                if col.model_name.lower() in {key.lower() for key in seen}:
                    build.find("name-clash", col.ident, col.model_name, "two columns of %s have this name in the model "
                               "(letter case is ignored): Power BI refuses it; the view's name %s written, give one "
                               "another name in the design" % (model.name, col.name))
                    col.model_name = col.name
                seen[col.model_name] = col
        names[model.name] = seen

    def model_column(ident):
        if ident not in columns:
            return None, None
        table, col = columns[ident]
        model = owner.get(table.ident)
        return (model, col) if model else (None, col)

    relationships = []
    for rel in design.relationships:
        from_model, from_col = model_column((COLUMN_ID.findall(rel.cells.get("from", "")) or [None])[0])
        to_model, to_col = model_column((COLUMN_ID.findall(rel.cells.get("to", "")) or [None])[0])
        if not from_model or not to_model:
            build.find("relationship", rel.ident, rel.cells.get("from", ""), "a side names no column of a view a model table reads")
            continue
        from_col.many = True
        types = (data_type(from_col.type_text), data_type(to_col.type_text))
        if None not in types and types[0] != types[1]:
            build.find("practice-6", rel.ident, "relationship", "its two columns differ in type: %s %s (%s), %s %s (%s); "
                       "give both one type in the views" % (from_col.ident, types[0], from_col.type_text, to_col.ident,
                                                             types[1], to_col.type_text))
        cardinality = rel.cells.get("cardinality", "").lower()
        direction = rel.cells.get("direction", "").lower()
        if not cardinality or cardinality.startswith("missing"):
            build.hold(rel.ident, "cardinality of %s missing in the design; many to one written (From the many side)" % rel.ident)
        lines = ["relationship %s" % rel.ident]
        if "one to one" in cardinality:
            lines.append("\tfromCardinality: one")
        if "many to many" in cardinality:
            lines.append("\ttoCardinality: many")
        if "both" in direction:
            lines.append("\tcrossFilteringBehavior: bothDirections")
            if "because" not in direction:
                build.find("practice-4", rel.ident, "relationship", "filters in both directions with no reason given")
        if "inactive" in cardinality or "inactive" in direction:
            lines.append("\tisActive: false")
        lines.append("\tfromColumn: %s.%s" % (tmdl_name(from_model.name), tmdl_name(from_col.model_name)))
        lines.append("\ttoColumn: %s.%s" % (tmdl_name(to_model.name), tmdl_name(to_col.model_name)))
        relationships.append("\n".join(lines))

    homes = {model.name: model for model in design.model_tables}
    loose = []
    for measure in design.measures:
        if measure.home in homes:
            homes[measure.home].measures.append(measure)
        else:
            build.hold(measure.ident, "home table of %s: %s" % (measure.name, "not stated" if not measure.home
                                                                  else "%s is no model table" % measure.home))
            loose.append(measure)
    seen_measures = {}
    for measure in design.measures:
        key = measure.name.lower()
        if key in seen_measures:
            build.find("name-clash", measure.ident, measure.name, "the measure %s has the name of %s; Power BI names are "
                       "unique and ignore letter case" % (measure.ident, seen_measures[key]))
        seen_measures.setdefault(key, measure.ident)
        home = homes.get(measure.home)
        if home is not None and home.reads in by_table:
            for col in by_table[home.reads].columns:
                if col.model_name.lower() == key:
                    build.find("name-clash", measure.ident, measure.name, "the column %s of %s has the same name (letter "
                               "case is ignored): Power BI refuses it; give the column or the measure another name in the "
                               "design" % (col.ident, home.name))
    for hierarchy in design.hierarchies:
        if getattr(hierarchy, "open", None):
            build.hold(hierarchy.ident, "hierarchy %s not written: none until %s is answered" % (hierarchy.name, hierarchy.open))
            continue
        models = {model_column(ident)[0] for _, ident in hierarchy.levels if ident}
        models.discard(None)
        if len(models) != 1 or any(ident is None for _, ident in hierarchy.levels):
            build.find("hierarchy", hierarchy.ident, hierarchy.name, "its levels are not all columns of one model table")
            continue
        models.pop().hierarchies.append(hierarchy)

    storage = (design.opening.get("storage mode") or "").lower()
    if not storage or storage.startswith("missing"):
        storage = (settings["storage"] or "").lower()
    mode = "directQuery" if "directquery" in storage.replace(" ", "") else "import"
    if getattr(design, "storage_open", None) and storage:
        build.hold("opening", "storage mode open in the design (%s); %s written from the build settings" % (design.storage_open, mode))
    if "import" not in storage and "directquery" not in storage.replace(" ", ""):
        build.hold("opening", "storage mode: %s; import written" % (storage or "not set"))
    view_schema = settings["view_schema"] or "<<schema of the reporting views: not set>>"

    known = {}                                  # model table -> set of column and measure names
    for model in design.model_tables:
        known[model.name] = set(names.get(model.name, {})) | {m.name for m in model.measures}
    if loose:
        known["_Measures"] = {m.name for m in loose}
    measure_names = {m.name for m in design.measures}

    def check_dax(item, text):
        for quoted, plain, inside in DAX_REF.findall(text or ""):
            table = (quoted.replace("''", "'") if quoted else plain) or None
            if table is None:
                if inside not in measure_names and not any(inside in cols for cols in known.values()):
                    build.find("dax-reference", item, "[%s]" % inside, "names no measure or column of the model")
            elif table not in known:
                build.find("dax-reference", item, table, "names no table of the model")
            elif inside not in known[table]:
                build.find("dax-reference", item, "%s[%s]" % (table, inside), "names no column or measure of that table")
        stripped = re.sub(r'"[^"]*"|//[^\n]*|--[^\n]*|/\*.*?\*/', "", text or "", flags=re.S)
        if "/" in stripped:
            build.find("practice-9", item, "/", "a division with / instead of DIVIDE")

    files = {}
    date_tables = [model for model in design.model_tables if model.date_table]
    if len(date_tables) > 1:
        build.find("practice-3", ", ".join(m.name for m in date_tables), "date table", "more than one model table is marked as the date table")
    for model in design.model_tables:
        lines = []
        table = by_table.get(model.reads)
        described(lines, "", "Reads the view %s (%s)." % (table.name if table else "?", model.reads or "no T item"))
        lines.append("table %s" % tmdl_name(model.name))
        if model.date_table and model.date_key:
            lines.append("\tdataCategory: Time")
        elif model.date_table:
            build.hold(model.name, "key of the date table %s: not given in the design; the table is not marked as the "
                       "date table" % model.name)
        lines.append("")
        for measure in model.measures:
            lines += measure_lines(build, measure, check_dax)
        own = {col.ident: col for col in (table.columns if table else [])}
        for col in (table.columns if table else []):
            kind = data_type(col.type_text)
            if kind is None:
                build.hold(col.ident, "type of %s: '%s' has no Power BI type; string written" % (col.name, col.type_text))
                kind = "string"
            lines += column_lines(build, model, col, kind, own)
        if model.date_table and model.date_key:
            key = own.get(model.date_key)
            if key is None:
                build.find("practice-3", model.name, "date table", "its key %s is no column of its view" % model.date_key)
            elif data_type(key.type_text) != "dateTime":
                build.find("practice-3", model.name, "date table", "its key %s %s is of type '%s', not a date: Power BI "
                           "marks a date table only on a date column" % (key.ident, key.name, key.type_text))
        for hierarchy in model.hierarchies:
            described(lines, "\t", "%s %s" % (hierarchy.ident, hierarchy.name))
            lines.append("\thierarchy %s" % tmdl_name(hierarchy.name))
            for level, ident in hierarchy.levels:
                lines.append("\t\tlevel %s" % tmdl_name(level))
                lines.append("\t\t\tcolumn: %s" % tmdl_name(columns[ident][1].model_name))
            lines.append("")
        if table is not None:
            lines.append("\tpartition %s = m" % tmdl_name(model.name))
            lines.append("\t\tmode: %s" % mode)
            lines.append("\t\tsource =")
            lines.append("\t\t\t\tlet")
            lines.append("\t\t\t\t    Source = Sql.Database(Server, Database),")
            lines.append('\t\t\t\t    Data = Source{[Schema="%s", Item="%s"]}[Data]' % (view_schema, table.name))
            lines.append("\t\t\t\tin")
            lines.append("\t\t\t\t    Data")
            lines.append("")
        files["tables/%s.tmdl" % model.name] = "\n".join(lines)
    if loose:
        lines = ["/// Measures whose home table the design does not give.", "table _Measures", ""]
        for measure in loose:
            lines += measure_lines(build, measure, check_dax)
        lines += ["\tcolumn Column", "\t\tdataType: string", "\t\tsourceColumn: Column", "\t\tisHidden", "",
                  "\tpartition _Measures = calculated", "\t\tmode: import", '\t\tsource = ROW("Column", BLANK())', ""]
        files["tables/_Measures.tmdl"] = "\n".join(lines)

    for rule in design.rules:
        role = rule.name
        if rule.dax is None:
            build.hold(rule.ident, "role %s not written: DAX row filter %s" % (role, rule.dax_none or "missing"))
            continue
        check_dax(rule.ident, rule.dax)
        found = DAX_REF.search(rule.dax)
        table = getattr(rule, "table", None) or (found.group(1).replace("''", "'") if found and found.group(1)
                                                  else (found.group(2) if found else None))
        if not table:
            build.hold(rule.ident, "the table the row filter of %s is on: not named in its DAX" % role)
            continue
        if table in homes and homes[table].measures:
            build.find("practice-19", rule.ident, table, "the row filter is on a table that holds measures (a fact); "
                       "filter a dimension table instead")
        lines = []
        described(lines, "", "%s. Role in OBIEE: %s" % (rule.ident, rule.role))
        lines.append("role %s" % tmdl_name(role))
        lines.append("\tmodelPermission: read")
        lines.append("")
        expression = rule.dax.strip()
        if "\n" in expression:
            lines.append("\ttablePermission %s =" % tmdl_name(table))
            lines += ["\t\t\t" + part for part in expression.split("\n")]
        else:
            lines.append("\ttablePermission %s = %s" % (tmdl_name(table), expression))
        lines.append("")
        files["roles/%s.tmdl" % role] = "\n".join(lines)
        if role not in groups:
            build.hold(rule.ident, "Entra ID group of the role %s: not set" % role)

    server = settings["server"] or "<<server: not set>>"
    database = settings["database"] or "<<database: not set>>"
    for key, value in (("server", settings["server"]), ("database", settings["database"])):
        if not value:
            build.hold("settings", "%s: not set (a parameter of the model, can be set at deployment)" % key)
    files["expressions.tmdl"] = "\n".join([
        'expression Server = "%s" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]' % server.replace('"', '""'),
        "",
        'expression Database = "%s" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]' % database.replace('"', '""'),
        ""])
    files["relationships.tmdl"] = "\n\n".join(relationships) + ("\n" if relationships else "")
    files["database.tmdl"] = "database\n\tcompatibilityLevel: 1567\n"
    files["model.tmdl"] = "\n".join([
        "model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tdiscourageImplicitMeasures",
        "\tsourceQueryCulture: en-US", "", "\tannotation __PBI_TimeIntelligenceEnabled = 0", ""])
    return files, owner, mode


SUMMARIZE_BY = {"none": "none", "sum": "sum", "average": "average", "minimum": "min", "maximum": "max", "count": "count",
                "distinct count": "distinctCount"}
NUMBERS = ("int64", "decimal", "double")


def column_lines(build, model, col, kind, own):
    """One column of a model table, as the spec gives it (Story 10.10): its name in the model, the date table's key,
    summarise, hidden, display folder and sort-by column only where the design states them; Power BI's default
    elsewhere. The practices are checked, never applied."""
    lines = []
    described(lines, "\t", "%s, from %s" % (col.ident, re.sub(r"\s*\[kb:[^\]]+\]", "", col.comes_from)))
    lines.append("\tcolumn %s" % tmdl_name(col.model_name))
    lines.append("\t\tdataType: %s" % kind)
    if model.date_table and col.ident == model.date_key:
        lines.append("\t\tisKey")
    lines.append("\t\tsourceColumn: %s" % col.name)
    if col.summarize:
        lines.append("\t\tsummarizeBy: %s" % SUMMARIZE_BY.get(col.summarize.lower(), col.summarize))
    if col.shown is False:
        lines.append("\t\tisHidden")
    if col.folder:
        lines.append("\t\tdisplayFolder: %s" % col.folder)
    if col.sort_by:
        other = own.get(col.sort_by)
        if other is None:
            build.find("sort-by", col.ident, col.model_name, "sorted by %s, which is no column of the same model table"
                       % col.sort_by)
        else:
            lines.append("\t\tsortByColumn: %s" % tmdl_name(other.model_name))
    lines.append("")
    if col.listed and col.shown is None:
        build.hold(col.ident, "whether %s is hidden: open in the design (%s); shown written, as Power BI does"
                   % (col.model_name, col.open or "no question named"))
    if col.shown is True:
        if col.many or re.search(r"(_key|_id|_wid)$", col.name.lower()):
            build.find("practice-14", col.ident, col.model_name, "a key or technical column (%s) is not hidden" % (
                "the many side of a relationship" if col.many else "its name ends in _key, _id or _wid"))
        if model.measures and kind in NUMBERS and (col.summarize or "").lower() != "none":
            build.find("practice-7", col.ident, col.model_name, "a numeric column of a fact is shown and adds up by "
                       "itself (%s): hide it, or set it not to summarise" % (col.summarize or "Power BI's default"))
    return lines


def measure_lines(build, measure, check_dax):
    lines = []
    if not measure.description:
        build.find("practice-8", measure.ident, measure.name, "no description")
    described(lines, "\t", "%s%s" % ("%s. " % measure.ident, measure.description or ""))
    if measure.dax is None:
        expression = 'ERROR("%s")' % build.hold(measure.ident, "DAX of %s: %s" % (measure.name, measure.dax_none or "missing")).replace('"', "'")
    else:
        expression = measure.dax.strip()
        head = re.match(r"^\s*'?([^=\[\(']+?)'?\s*=\s*(.*)$", expression, re.S)
        if head and head.group(1).strip() == measure.name:
            expression = head.group(2).strip()
        check_dax(measure.ident, expression)
    if "\n" in expression:
        lines.append("\tmeasure %s =" % tmdl_name(measure.name))
        lines += ["\t\t\t" + part for part in expression.split("\n")]
    else:
        lines.append("\tmeasure %s = %s" % (tmdl_name(measure.name), expression))
    if measure.format:
        lines.append("\t\tformatString: %s" % measure.format)
    else:
        build.find("practice-8", measure.ident, measure.name, "no format")
    if measure.folder:
        lines.append("\t\tdisplayFolder: %s" % measure.folder)
    lines.append("")
    return lines


def project_files(area, model_files_):
    """Every file of the PBIP project: path under model/ -> text."""
    sm = "%s.SemanticModel" % area
    rp = "%s.Report" % area
    files = {"%s/definition/%s" % (sm, name): text for name, text in model_files_.items()}
    files["%s/definition.pbism" % sm] = json.dumps({"version": "4.0", "settings": {}}, indent=2) + "\n"
    files["%s/.platform" % sm] = json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": area},
        "config": {"version": "2.0", "logicalId": guid(area, "SemanticModel")}}, indent=2) + "\n"
    files["%s/definition.pbir" % rp] = json.dumps({"version": "1.0", "datasetReference": {"byPath": {"path": "../%s" % sm}}},
                                                  indent=2) + "\n"
    files["%s/report.json" % rp] = json.dumps({
        "config": json.dumps({"version": "5.43", "themeCollection": {}}),
        "layoutOptimization": 0, "resourcePackages": [],
        "sections": [{"config": "{}", "displayName": "Page 1", "displayOption": 1, "filters": "[]", "height": 720.0,
                      "name": "ReportSection", "ordinal": 0, "visualContainers": [], "width": 1280.0}]}, indent=2) + "\n"
    files["%s/.platform" % rp] = json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": area},
        "config": {"version": "2.0", "logicalId": guid(area, "Report")}}, indent=2) + "\n"
    files["%s.pbip" % area] = json.dumps({"version": "1.0", "artifacts": [{"report": {"path": rp}}],
                                          "settings": {"enableAutoRecovery": True}}, indent=2) + "\n"
    return files


def deploy_text(build, design, area, views, mode, groups, settings):
    shared_idents = {table.ident for table in design.tables if getattr(table, "shared", False)}
    own = {ident: name for ident, name in views.items() if ident not in shared_idents}
    shared = {ident: name for ident, name in views.items() if ident in shared_idents}
    rows = ["# Deploying the semantic layer of %s" % area, "",
            "Written by `python tools/kb.py build-model` from the reviewed design (%s). This is the semantic layer only: "
            "the dashboard work comes after it is compared with OBIEE and signed off. Tick each step when done." % design.status, "",
            "Open points (the placeholders): %d. They are listed in `placeholders.csv`; each must be settled before the "
            "step that needs it." % len(build.placeholders), "",
            "## 1. The reporting views", "",
            "- [ ] Data Engineering has filled in `gold-names.csv`, and `build-model` was run again (no `gold name missing` left).",
            "- [ ] Each script in `views/` is run on %s, schema %s, by someone allowed to create views there (%d views): %s." % (
                settings["database"] or "the SQL endpoint (not set yet)", settings["view_schema"] or "(not set yet)",
                len(own), ", ".join(sorted(own.values())) or "none"),
            "- [ ] The shared views it reads are deployed and their data confirmed (each by its own script, "
            "`artifacts/shared-views/<view>/<view>.sql`; %d): %s." % (len(shared), ", ".join(sorted(shared.values())) or "none"),
            "- [ ] Each view returns rows: `SELECT COUNT(*)` on each.", "",
            "## 2. The semantic model", "",
            "- [ ] Open `model/%s.pbip` in Power BI Desktop. If Desktop does not open it, deploy the folder "
            "`model/%s.SemanticModel` through the workspace's Git integration or with Tabular Editor instead." % (area, area),
            "- [ ] Set the parameters Server and Database to the SQL endpoint (Transform data, Edit parameters).",
            "- [ ] Refresh. Every table loads without error.",
            "- [ ] Publish to the workspace of the test stage (or commit the folder to the workspace's Git repository).", "",
            "## 3. Connection and refresh", "",
            "- [ ] In the Power BI service, set the credentials of the data source (the SQL endpoint).",
            "- [ ] Storage mode %s: %s" % (mode, "schedule a refresh after gold is loaded each day." if mode == "import"
                                          else "no refresh to schedule; check that the queries are fast enough."), "",
            "## 4. Security", ""]
    for rule in design.rules:
        group = groups.get(rule.name)
        if rule.dax is None:
            rows.append("- [ ] %s %s: not built yet (no DAX row filter in the design). Settle it before the model is used." % (rule.ident, rule.name))
        else:
            rows.append("- [ ] Put the Entra ID group %s into the role %s (%s)." % (group or "(to be given)", rule.name, rule.ident))
    if not design.rules:
        rows.append("- The design has no security rule.")
    rows += ["- [ ] Test each role with a user of that role (View as role), as the test plan says.", "",
             "## 5. Use", "",
             "- [ ] Give Build permission to the users who build their own reports.",
             "- [ ] Endorse the model (Promoted; Certified once signed off).", "",
             "## 6. Compare with OBIEE, then sign off", "",
             "- [ ] Run `python tools/kb.py build-compare --area \"%s\"` and follow `compare/README.md`." % area,
             "- [ ] Every comparison is exactly equal. Then the model is signed off and its dashboard work can start.", ""]
    return "\n".join(rows)


def command_build_model(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    area = kb_store.take_option(argv, "--area")
    rules = kb_store.take_option(argv, "--rules", RULES)
    partial = kb_store.take_flag(argv, "--partial")
    if argv:
        raise Stop("build-model takes no other argument: %s. Run: python tools/kb.py build-model --help" % " ".join(argv))
    if not area:
        raise Stop("give the subject area: --area \"<subject area>\"")
    folder = paths.area_folder(area)
    design_path, spec_path, check_path = kb_spec.paths_of(paths, area)
    text = kb_spec.DesignText(design_path) if os.path.isfile(design_path) else None
    if text is not None and not text.status.startswith(STATUS_REVIEWED):
        raise Stop("%s is not reviewed (its status line: '%s'). The semantic layer is built only from a reviewed "
                   "design: review it first." % (design_path, text.status))
    spec, check = kb_spec.run_check(design_path, spec_path, check_path, partial)
    if check.findings:
        raise Stop("the build spec %s does not pass check-spec (%d findings, in %s): correct it, or write it again "
                   "from the design, then build" % (spec_path, len(check.findings), check_path))
    gold = kb_gold.read_file(os.path.join(folder, kb_gold.FILE))
    design = design_from_spec(spec, gold)
    name = spec.get("subject_area") or area
    settings, groups, had_rules = read_settings(rules)
    build = Build(name)
    if not had_rules:
        build.hold("settings", "the team's rules %s are missing: every build setting is not set" % rules)
    if not gold:
        build.hold("gold", "gold-names.csv is missing or empty: run gold-names, and Data Engineering fills it in")
    out = os.path.join(folder, OUT)
    for old in ("views", "model"):
        shutil.rmtree(os.path.join(out, old), ignore_errors=True)
    shared_folder = os.path.join(os.path.dirname(os.path.dirname(folder)), kb_views.FOLDER)
    views = view_scripts(build, design, gold, settings, out, shared_folder)
    tmdl, owner, mode = model_files(build, design, settings, groups, None)
    for path, text in sorted(project_files(name, tmdl).items()):
        write_text(os.path.join(out, "model", path), text)
    write_text(os.path.join(out, "DEPLOY.md"), deploy_text(build, design, name, views, mode, groups, settings))
    to_do = [(item, "not in the spec yet") for item in check.to_do]
    for file_name, header, rows in (("placeholders.csv", ["item", "what", "written"], build.placeholders),
                                    ("model-check.csv", ["rule", "item", "object", "detail"], build.findings),
                                    ("to-do.csv", ["item", "why"], to_do)):
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, file_name), "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
    built = {
        "views": (len(views), len(design.tables)),
        "model tables": (sum(1 for t in design.tables if t.ident in owner), len(design.tables)),
        "columns": (sum(len(t.columns) for t in design.tables if t.ident in owner), sum(len(t.columns) for t in design.tables)),
        "relationships": (tmdl["relationships.tmdl"].count("relationship "), len(design.relationships)),
        "measures": (sum(1 for m in design.measures if m.dax is not None), len(design.measures)),
        "hierarchies": (sum(len(m.hierarchies) for m in design.model_tables), len(design.hierarchies)),
        "roles": (sum(1 for path in tmdl if path.startswith("roles/")), len(design.rules)),
    }
    print("built:      %s" % out)
    print("design:     %s (%s)" % (os.path.join(folder, DESIGN), design.status))
    print("items:      %s" % "; ".join("%s %d of %d" % (kind, done, total) for kind, (done, total) in built.items()))
    print("storage:    %s" % mode)
    print("placeholders: %d -> %s" % (len(build.placeholders), os.path.join(out, "placeholders.csv")))
    for item, what, _ in build.placeholders:
        print("  %-10s %s" % (item, what))
    print("model-check: %d -> %s" % (len(build.findings), os.path.join(out, "model-check.csv")))
    for rule, item, obj, detail in build.findings:
        print("  %-14s %-8s %s: %s" % (rule, item, obj, detail))
    print("deploy:     %s" % os.path.join(out, "DEPLOY.md"))
    if partial:
        print("still to do: %d item(s) of the design -> %s (a part of the model: the build is complete when a "
              "build without --partial passes)" % (len(to_do), os.path.join(out, "to-do.csv")))
    return 3 if build.placeholders or build.findings else 0
