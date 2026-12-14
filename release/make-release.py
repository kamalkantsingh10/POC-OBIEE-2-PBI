#!/usr/bin/env python3
"""Make the release zip: everything a team needs to run the workflow, nothing to build it.

    python3 release/make-release.py [--out <folder>] [--name <name>]

Run ./build.sh first: the jars come from build/. The zip holds the files git tracks under the
folders below (never a Knowledge Base, never artifacts/), the three jars, and the hand-made
linked estate as an example export. It never holds the source, the planning documents, the tests
or a real estate's export (a repository export carries connection pools with passwords).
"""
import argparse, datetime, os, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = [".agents/", ".claude/", ".github/", "_bmad/", "skills/", "tools/", "custom_instructions/",
        "docs/", "knowledge/", "samples/", "README.md", ".gitattributes"]
DROP_TOOLS = ("tools/fixtures/",)
JARS = ["build/obi2pbi.jar", "build/kb-extract.jar", "build/table-lineage.jar"]
EXAMPLE = "src/test/fixtures/linked-estate"          # rpd/ and catalog/ of a small estate whose catalog links
EXAMPLE_AS = "samples/example-export"
USER_CONFIG = "_bmad/config.user.toml"               # holds the developer's name: written generic instead

EXAMPLE_README = """# An example export

A small, hand-made OBIEE estate (one subject area, two tables) whose repository and Web Catalog belong
together: its reports link to its subject area, which a real sample from two systems never does. It is
for trying the steps without a real export: the Knowledge Base, the subject area, the table lineage,
the gold names, the stocktake, and the AI steps on its one subject area. It has reports but no
dashboard, so the dashboard steps have nothing to work on.

To use it, copy both folders into the input folder and go on from step 2 of the guide:

    xcopy /E /I samples\\example-export\\rpd     knowledge\\input\\rpd
    xcopy /E /I samples\\example-export\\catalog knowledge\\input\\catalog

Start again with a real export with `python tools\\kb.py reset`.
"""

START_HERE = """# Start here

This is a release of the OBIEE to Power BI migration toolkit: ready to run, nothing to build.

You need Java 11 or later and Python 3.8 or later, nothing else. The jars are in build\\.

1. Read docs\\how-to-execute-the-workflow.md: the steps from the OBIEE export to sign-off.
2. Read docs\\agents.md: the four AI agents (Kattappa, Sivagami, Bhallaladeva, Baahubali) and their menus.
   They run in Claude Code (.claude\\) or GitHub Copilot (.github\\agents\\, .agents\\).
3. To try it without a real export, use samples\\example-export (its README says how).
   The other folders of samples\\ hold what earlier runs wrote (as-is documents, designs, test plans,
   a pilot build): examples of each output, to read, not inputs.

Release: {name}, made {date} from commit {commit}.
"""


def tracked():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def wanted(path):
    if not any(path == k or path.startswith(k) for k in KEEP):
        return False
    if path.startswith(DROP_TOOLS):
        return False
    name = os.path.basename(path)
    if path.startswith("tools/") and name.startswith("test_"):
        return False
    return "__pycache__" not in path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "release"))
    ap.add_argument("--name")
    a = ap.parse_args()
    for jar in JARS:
        if not os.path.isfile(os.path.join(ROOT, jar)):
            print("error: %s is missing: run ./build.sh first" % jar, file=sys.stderr)
            return 2
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, check=True,
                           capture_output=True, text=True).stdout.strip()
    today = datetime.date.today().isoformat()
    name = a.name or "obiee-to-pbi-%s-%s" % (today, commit)
    os.makedirs(a.out, exist_ok=True)
    target = os.path.join(a.out, name + ".zip")
    files = sorted(p for p in tracked() if wanted(p) and os.path.isfile(os.path.join(ROOT, p)))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            if p == USER_CONFIG:
                text = open(os.path.join(ROOT, p), encoding="utf-8").read()
                text = "\n".join('user_name = "Team"' if l.startswith("user_name") else l for l in text.split("\n"))
                z.writestr(name + "/" + p, text)
            else:
                z.write(os.path.join(ROOT, p), name + "/" + p)
        for jar in JARS:
            z.write(os.path.join(ROOT, jar), name + "/" + jar)
        n = 0
        for base, _, names in os.walk(os.path.join(ROOT, EXAMPLE)):
            for f in sorted(names):
                full = os.path.join(base, f)
                rel = os.path.relpath(full, os.path.join(ROOT, EXAMPLE)).replace(os.sep, "/")
                z.write(full, "%s/%s/%s" % (name, EXAMPLE_AS, rel)); n += 1
        z.writestr("%s/%s/README.md" % (name, EXAMPLE_AS), EXAMPLE_README)
        z.writestr(name + "/START-HERE.md", START_HERE.format(name=name, date=today, commit=commit))
    print("release:  %s" % target)
    print("files:    %d tracked, %d jars, %d of the example export" % (len(files), len(JARS), n))
    print("size:     %d bytes" % os.path.getsize(target))
    if dirty:
        print("warning:  the working tree has uncommitted changes; the zip holds them, not commit %s alone" % commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
