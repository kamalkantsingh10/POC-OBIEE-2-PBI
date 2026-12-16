"""decide: record one of the Operator's verdicts on a tab's matches in decisions.csv (story 7.2).

The verdict is the Operator's. The agent runs this command only with what the Operator said in the chat: the
item, confirmed or rejected, the column when the item has several, and the Operator's reason in their words.
The command keeps the file in the contract of docs/skill-conventions.md, section 10.8, so that no model writes
CSV by hand. It checks what it can without the Knowledge Base (the item exists, a proposal exists when no column
is named); whether a named column is a row of the Knowledge Base is for check-matches, which is run afterwards.

A verdict on an item and column that already has one replaces it, and the command says what it replaced. Every
other row stays as it was, byte for byte.
"""

import os

import kb_matches
import kb_store
from kb_store import Stop

DECISIONS = ("confirmed", "rejected")

HELP = """usage: python tools/kb.py decide --tab <dashboard>/<tab> <item_id> confirmed|rejected
                [--row <row identifier>] [--note "<the Operator's reason>"] [--artifacts <folder>]

Records one verdict of the Operator in the tab's decisions.csv (docs/skill-conventions.md, section 10.8).
Run it only with what the Operator said: the verdict is theirs, never the agent's.

  <item_id>              the item, as in matches.csv
  confirmed | rejected   the verdict
  --row <id>             the column the verdict is about. Leave it out when the item has exactly one proposed
                         column. With confirmed, a column that was not proposed is the Operator's correction: the
                         column to use instead. [kb:...] around it is taken off.
  --note "<text>"        the Operator's reason, in their words; may be left out

A verdict for an item and column that already has one replaces it (the command says so); nothing else in the
file changes. Afterwards run: python tools/kb.py check-matches --tab <dashboard>/<tab>

A rejection is of a proposed column. To use a column that was not proposed, record it as confirmed with --row.

Exit codes: 0 recorded; 2 wrong usage, an unknown item, a column needed and not given, a rejection of a column
that was not proposed, or a file that cannot be read; nothing is written then."""


def _bare(row_id):
    """A row identifier as the file holds it: without [kb: and ] if they were copied along."""
    text = row_id.strip()
    if text.startswith("[kb:") and text.endswith("]"):
        text = text[4:-1]
    return text.replace("\\]", "]").replace("\\\\", "\\")


def _proposed(matches, item):
    """The columns proposed for an item, in file order."""
    return [matches.get(row, "row_id") for row in matches.rows
            if matches.get(row, "item_id") == item and matches.get(row, "status") == "proposed"
            and matches.get(row, "row_id")]


def decide(folder, item, decision, row_id, note):
    """Records the verdict; returns (the row written, the row it replaced or None)."""
    notes = []
    for name in (kb_matches.ITEMS_FILE, kb_matches.MATCHES_FILE):
        if not os.path.isfile(os.path.join(folder, name)):
            raise Stop("%s has no %s: the tab's matches are written first (trace for a tab with an FSD, tab-matches "
                       "for one without)." % (folder, name))
    items = kb_matches.read_file(folder, kb_matches.ITEMS_FILE, kb_matches.ITEMS_COLUMNS, notes)
    matches = kb_matches.read_file(folder, kb_matches.MATCHES_FILE, kb_matches.MATCHES_COLUMNS, notes)
    kinds = {items.get(row, "item_id"): items.get(row, "kind") for row in items.rows}
    if item not in kinds:
        known = [i for i in kinds if kinds[i] != kb_matches.REPLACES]
        raise Stop("no item %s in %s. Its items are: %s" % (item, kb_matches.ITEMS_FILE, ", ".join(known[:40])
                                                         + (" ..." if len(known) > 40 else "")))
    if kinds[item] == kb_matches.REPLACES:
        raise Stop("item %s names the page the tab replaces; it takes no verdict." % item)
    proposed = _proposed(matches, item)
    if decision == "rejected" and not proposed:
        raise Stop("item %s has no proposed column, so there is nothing to reject. An item nothing fits is left "
                   "without a verdict; to name the column to use, record it as confirmed with --row." % item)
    if decision == "rejected" and row_id and row_id not in proposed:
        raise Stop("a rejection is of a proposed column, and %s was not proposed for item %s. The proposed "
                   "columns are:\n%s" % (row_id, item, "\n".join("  " + p for p in proposed)))
    if row_id:
        key = row_id
    elif len(proposed) == 1:
        key = proposed[0]
    elif not proposed:
        raise Stop("item %s has no proposed column, so a verdict needs one: give --row <row identifier>, the column "
                   "the Operator named. (An item nothing fits is left without a verdict.)" % item)
    else:
        raise Stop("item %s has %d proposed columns; say which one with --row:\n%s"
                   % (item, len(proposed), "\n".join("  " + p for p in proposed)))

    path = os.path.join(folder, kb_matches.DECISIONS_FILE)
    original = b""
    rows = []
    header = kb_matches.DECISIONS_COLUMNS
    if os.path.isfile(path):
        existing = kb_matches.read_file(folder, kb_matches.DECISIONS_FILE, kb_matches.DECISIONS_COLUMNS, notes)
        header = existing.header
        rows = existing.rows
        with open(path, "rb") as handle:
            original = handle.read()

    def as_row(values):
        return [values.get(column, "") for column in header]

    new = as_row({"item_id": item, "decision": decision, "row_id": row_id, "note": note})
    replaced = None
    for at, row in enumerate(rows):
        if row[header.index("item_id")] != item:
            continue
        theirs = row[header.index("row_id")] or (proposed[0] if len(proposed) == 1 else "")
        if theirs == key:
            replaced = row
            rows = rows[:at] + [new] + rows[at + 1:]
            break
    if replaced is None and original:
        text = original.decode("utf-8")
        if not text.endswith("\n"):
            text += "\n"
        data = (text + kb_matches.render_csv(header, [new]).split("\n", 1)[1]).encode("utf-8")
    else:
        data = kb_matches.render_csv(header, rows if replaced is not None else [new]).encode("utf-8")
    partial = path + ".writing"
    try:
        with open(partial, "wb") as handle:
            handle.write(data)
        os.replace(partial, path)
    except OSError as error:
        raise Stop("cannot write %s: %s" % (path, error.strerror or error))
    return new, replaced


def command_decide(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    tab = kb_store.take_option(argv, "--tab")
    row_id = _bare(kb_store.take_option(argv, "--row", "") or "")
    note = kb_store.take_option(argv, "--note", "") or ""
    for argument in argv:
        if argument.startswith("--"):
            raise Stop("unknown option '%s'. Run: python tools/kb.py decide --help" % argument)
    if tab is None:
        raise Stop("no tab given: add --tab <dashboard>/<tab>")
    if len(argv) != 2:
        raise Stop("give the item and the verdict: decide --tab <dashboard>/<tab> <item_id> confirmed|rejected")
    item, decision = argv
    if decision not in DECISIONS:
        raise Stop("the verdict is confirmed or rejected, not '%s'" % decision)
    if "\n" in note or "\r" in note:
        note = " ".join(note.split())
    folder = paths.tab_folder(tab)
    if not os.path.isdir(folder):
        raise Stop("the tab's folder %s was not found." % folder)
    new, replaced = decide(folder, item, decision, row_id, note)
    print("recorded:   %s %s%s, in %s" % (item, decision, " " + row_id if row_id else " (its one proposed column)",
                                          os.path.join(folder, kb_matches.DECISIONS_FILE)))
    if replaced is not None:
        print("replaced:   the earlier verdict on the same item and column: %s" % ", ".join(replaced))
    print("next:       python tools/kb.py check-matches --tab %s" % tab)
    return 0
