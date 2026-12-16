#!/usr/bin/env python3
"""The tools that work on the Knowledge Base after the jar has written it.

    python tools/kb.py <command> [arguments]

Python 3.8 or later, standard library only. The commands fetch and check; none of them answers a
question (Architecture AD-19). Exit codes: 0 done; 2 wrong usage or a query that could not be run;
3 done, and problems were found.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kb_areas  # noqa: E402
import kb_assemble  # noqa: E402
import kb_build  # noqa: E402
import kb_spec  # noqa: E402
import kb_citations  # noqa: E402
import kb_compare  # noqa: E402
import kb_decide  # noqa: E402
import kb_doccheck  # noqa: E402
import kb_dummy  # noqa: E402
import kb_find  # noqa: E402
import kb_gold  # noqa: E402
import kb_lineage  # noqa: E402
import kb_matches  # noqa: E402
import kb_reset  # noqa: E402
import kb_sql  # noqa: E402
import kb_status  # noqa: E402
import kb_stocktake  # noqa: E402
import kb_store  # noqa: E402
import kb_tabmatches  # noqa: E402
import kb_shared  # noqa: E402
import kb_units  # noqa: E402
import kb_used  # noqa: E402

COMMANDS = [
    ("load", "load the Knowledge Base (knowledge/full/csv) into its database, and write knowledge/schema.md",
     kb_store.command_load),
    ("sql", "run one SELECT on the database and print the rows, each row identifier as a citation",
     kb_sql.command_sql),
    ("check-citations", "check that every citation in a document names a row of the Knowledge Base",
     kb_citations.command_check_citations),
    ("areas", "list the subject areas, and whether each has a current database of its own",
     kb_areas.command_areas),
    ("slice", "cut the database of one subject area (done for you by every command that takes --area)",
     kb_areas.command_slice),
    ("units", "list the units of work of one subject area, in the order to write them", kb_units.command_units),
    ("shared-views", "list the reporting views (one per business table) and the subject areas that read each",
     kb_shared.command_shared_views),
    ("unit", "print one unit of work of a subject area: everything about it, joined, each row with its citation",
     kb_units.command_unit),
    ("used", "print what the tabs use of one subject area, and what they leave out (see units --used)",
     kb_used.command_used),
    ("assemble-doc", "join the parts a skill wrote into the document, keeping answers typed into it safe",
     kb_assemble.command_assemble_doc),
    ("check-doc", "check a document a skill wrote: every required row cited, every citation and answer real",
     kb_doccheck.command_check_doc),
    ("answer", "record the answer to an open question (Q<n>), or close a finding (F<n>), in the document itself",
     kb_assemble.command_answer),
    ("fold-answers", "one-off: move an old <name>.answers.md into its document and delete the file",
     kb_assemble.command_fold_answers),
    ("check-matches", "check a tab's matches (and the decisions) against fsd.md and the Knowledge Base",
     kb_matches.command_check_matches),
    ("stocktake", "write the map of the estate (artifacts/stocktake.md): what depends on what, what nothing uses, an order of work",
     kb_stocktake.command_stocktake),
    ("status", "write where every subject area and tab stands (artifacts/status.csv), and print the next steps",
     kb_status.command_status),
    ("tab-matches", "write a tab's matches from the reports placed on it, for a tab that is migrated as it is (no FSD)",
     kb_tabmatches.command_tab_matches),
    ("decide", "record one of the Operator's verdicts on a tab's matches in decisions.csv, as they said it",
     kb_decide.command_decide),
    ("find", "list the columns, or with --pages the dashboard pages and reports, that a term may mean, ranked",
     kb_find.command_find),
    ("gold-names", "write each subject area's list of database tables and columns for Data Engineering to fill in with gold names",
     kb_gold.command_gold_names),
    ("table-lineage", "write the table-lineage sheet (presentation table to database table, one row per chain) for the estate and each subject area",
     kb_lineage.command_table_lineage),
    ("check-spec", "check the build spec the agent wrote from a reviewed design against that design (every item, every value word for word)",
     kb_spec.command_check_spec),
    ("build-model", "generate a subject area's semantic layer from the checked build spec of its reviewed design: view scripts, the Power BI model (PBIP), the deployment checklist",
     kb_build.command_build_model),
    ("build-compare", "write the kit to compare a subject area's deployed semantic model with OBIEE, from its reviewed test plan",
     kb_compare.command_build_compare),
    ("compare", "compare two exported results of one test exactly, and list every difference",
     kb_compare.command_compare),
    ("reset", "empty the project of the last export and what was made from it, for a new export (lists first; deletes with --yes)",
     kb_reset.command_reset),
    ("dummy-data", "make invented rows for a subject area's new tables from its specification (code/dummy-data/spec.csv)",
     kb_dummy.command_dummy_data),
]

USAGE = """usage: python tools/kb.py <command> [arguments]

commands:
{commands}

Every command takes --knowledge <folder> (default: knowledge). Run a command with --help for its arguments.
Exit codes: 0 done; 2 wrong usage, or a query that could not be run; 3 done, and problems were found."""


def usage():
    width = max(len(name) for name, _, _ in COMMANDS)
    return USAGE.format(commands="\n".join("  %s  %s" % (name.ljust(width), what) for name, what, _ in COMMANDS))


def main(argv):
    kb_store.plain_output()
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(usage())
        return 0 if argv else 2
    for name, _, run in COMMANDS:
        if name == argv[0]:
            try:
                code = run(argv[1:])
            except kb_store.Stop as stop:
                print("error: %s" % stop, file=sys.stderr)
                code = 2
            kb_store.log_call(argv, code)
            return code
    print("error: no command '%s'\n\n%s" % (argv[0], usage()), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
