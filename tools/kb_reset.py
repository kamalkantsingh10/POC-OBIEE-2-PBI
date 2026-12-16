"""reset: a clean slate for a new export (story 10.4).

    python tools/kb.py reset                      lists what would be deleted; deletes nothing
    python tools/kb.py reset --yes                deletes it
    python tools/kb.py reset --artifacts [--yes]  also people's documents under artifacts/

Deletes the export in knowledge/input/rpd/ and knowledge/input/catalog/ (keeping the note in each), the
Knowledge Base in knowledge/full/ and the subject areas' databases in knowledge/areas/. It keeps
knowledge/schema.md, which is the same for every estate, and custom_instructions/. artifacts/ holds
people's work (answers, reviews, gold names from Data Engineering), so it is touched only with --artifacts.
Nothing is deleted without --yes. This module names no table and no column of the Knowledge Base.
"""
import os
import shutil

import kb_store
from kb_store import Stop, take_flag

NOTE = "PUT-THE-EXPORT-HERE.md"
INPUT_HALVES = ("rpd", "catalog")

HELP = """usage: python tools/kb.py reset [--yes] [--artifacts] [--knowledge <folder>] [--artifacts-folder <folder>]

Empties the project of the last export and what was made from it, so that a new export starts clean.
Without --yes it only lists what it would delete.

  Deleted:  knowledge/input/rpd/ and knowledge/input/catalog/ (all but the note PUT-THE-EXPORT-HERE.md),
            knowledge/full/ (the Knowledge Base) and knowledge/areas/ (the subject areas' databases)
  Kept:     knowledge/schema.md, custom_instructions/, and artifacts/ unless --artifacts is given

  --yes                       delete; without it nothing is deleted
  --artifacts                 also artifacts/: the documents, gold names, views and builds of the old
                              estate. People's work: list it first, and keep a copy if in doubt
  --knowledge <folder>        the knowledge folder (default: knowledge)
  --artifacts-folder <folder> the artifacts folder (default: artifacts)"""


def count_files(path):
    """The number of files under a path (1 for a file), following no links."""
    if os.path.isfile(path) or os.path.islink(path):
        return 1
    total = 0
    for _, _, files in os.walk(path):
        total += len(files)
    return total


def targets(knowledge, artifacts, with_artifacts):
    """What a reset deletes: a list of (label, paths, files). Each input half is one entry, its note left out."""
    found = []
    for half in INPUT_HALVES:
        folder = os.path.join(knowledge, "input", half)
        if not os.path.isdir(folder):
            continue
        paths = [os.path.join(folder, name) for name in sorted(os.listdir(folder)) if name != NOTE]
        if paths:
            found.append((folder + os.sep + " (all but " + NOTE + ")", paths, sum(count_files(p) for p in paths)))
    for name in ("full", "areas"):
        path = os.path.join(knowledge, name)
        if os.path.exists(path):
            found.append((path, [path], count_files(path)))
    if with_artifacts and os.path.exists(artifacts):
        found.append((artifacts, [artifacts], count_files(artifacts)))
    return found


def delete(path):
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path)
    else:
        os.remove(path)


def command_reset(argv):
    if take_flag(argv, "--help") or take_flag(argv, "-h"):
        print(HELP)
        return 0
    knowledge = kb_store.take_option(argv, "--knowledge", "knowledge")
    artifacts = kb_store.take_option(argv, "--artifacts-folder", "artifacts")
    sure = take_flag(argv, "--yes")
    with_artifacts = take_flag(argv, "--artifacts")
    if argv:
        raise Stop("reset takes no argument: %s" % " ".join(argv))
    if not os.path.isdir(knowledge):
        raise Stop("%s is not a folder: run reset from the project folder" % knowledge)

    found = targets(knowledge, artifacts, with_artifacts)
    if not found:
        print("nothing to delete: the project is clean")
        return 0
    for label, paths, files in found:
        print("%s  %s: %d file%s" % ("deleted:" if sure else "would delete:", label.replace(os.sep, "/"),
                                     files, "" if files == 1 else "s"))
        if sure:
            for path in paths:
                delete(path)
    kept = "kept:     %s/schema.md, custom_instructions/" % knowledge.replace(os.sep, "/")
    if not with_artifacts:
        kept += ", artifacts/ (add --artifacts to delete it too)"
    print(kept)
    if not sure:
        print("nothing deleted. To delete the above: python tools/kb.py reset --yes%s"
              % (" --artifacts" if with_artifacts else ""))
    return 0
