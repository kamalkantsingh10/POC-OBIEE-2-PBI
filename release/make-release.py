#!/usr/bin/env python3
"""Make the release zip: everything a team needs to run the workflow, nothing to build it.

    python3 release/make-release.py [--out <folder>] [--name <name>] [--oracle-sample]

Run ./build.sh first: the jars come from build/. The zip holds the files git tracks under the
folders below (never a Knowledge Base, never artifacts/), the three jars, and the hand-made linked
estate as an example export. It never holds the source, the planning documents, the tests or a
client's export.

--oracle-sample adds Oracle's SampleApp as a full-size export (sample-export/: repository and Web
Catalog, read from estates/, which git does not track), with its passwords blanked. It has no
licence to pass it on: never publish a release made with it in a public repository.
"""
import argparse, datetime, os, re, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = [".agents/", ".claude/", ".github/", "_bmad/", "skills/", "tools/", "custom_instructions/",
        "docs/", "knowledge/", "samples/", "README.md", ".gitattributes"]
DROP_TOOLS = ("tools/fixtures/",)
JARS = ["build/obi2pbi.jar", "build/kb-extract.jar", "build/table-lineage.jar"]
EXAMPLE = "src/test/fixtures/linked-estate"          # rpd/ and catalog/ of a small estate whose catalog links
EXAMPLE_AS = "samples/example-export"
SAMPLE_AS = "sample-export"
SAMPLE = [("rpd", "estates/sampleapp/rpd"), ("catalog", "estates/sampleapp-v607/catalog")]
# Folders of the sample catalog that hold only what the toolkit does not read, and most of its size:
# BI Publisher reports, mobile apps, Visual Analyzer projects.
SAMPLE_SKIP = ("05%2e+published+reporting", "mobile+app+designer", "00%2e+va+projects")
PASSWORD = re.compile(rb'(\b[\w.]*password\s*=\s*)("[^"]*"|\'[^\']*\')', re.I)
URL_PASSWORD = re.compile(rb'(\bdbPassword=)[^;&"\'<\s]+', re.I)      # in a connection string inside a script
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

SAMPLE_README = """# A sample export: repository and Web Catalog

Oracle's SampleApp, in the layout OBIEE exports:

    sample-export\\rpd\\       the repository (RPD) as MDS XML: oracle\\bi\\server\\base\\<ObjectType>\\*.xml
    sample-export\\catalog\\   the Web Catalog (SampleApp v607): dashboards, reports, prompts, filters

To use it, run these in the release's folder, then go on from step 2 of the guide:

    xcopy /E /I sample-export\\rpd     knowledge\\input\\rpd
    xcopy /E /I sample-export\\catalog knowledge\\input\\catalog

Unzip the release to a short path (C:\\obi, say): some catalog names are long.

Good to know:

- The two halves come from two different SampleApp versions. Each is read, but the catalog's reports
  do not link to the repository's columns. For an export whose halves link, see samples\\example-export.
- The catalog's BI Publisher, mobile app and Visual Analyzer folders are left out (the toolkit does
  not read them), so some dashboards point to objects that are not here: they are listed in errors.csv.
- Passwords in the files are blanked.
- This is Oracle's content, with no licence to pass it on: keep it inside the team.

Start again with a real export with `python tools\\kb.py reset`.
"""

START_HERE = """# Start here

This is a release of the OBIEE to Power BI migration toolkit: ready to run, nothing to build.

You need Java 11 or later and Python 3.8 or later, nothing else. The jars are in build\\.

1. Read docs\\how-to-execute-the-workflow.md: the steps from the OBIEE export to sign-off.
2. Read docs\\agents.md: the four AI agents (Kattappa, Sivagami, Bhallaladeva, Baahubali) and their menus.
   They run in Claude Code (.claude\\) or GitHub Copilot (.github\\agents\\, .agents\\).
3. To try it without a real export:
{sample}   - samples\\example-export: a tiny hand-made export whose repository and catalog link to each other.
   Each has a README that says how.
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


def blank_passwords(data):
    """The file's bytes with the value of every password emptied."""
    data = PASSWORD.sub(lambda m: m.group(1) + m.group(2)[:1] + m.group(2)[-1:], data)
    return URL_PASSWORD.sub(lambda m: m.group(1), data)


def add_sample(z, name):
    """Write sample-export/ into the zip; gives the number of files of each half, and of files blanked."""
    counts, blanked = [], 0
    for half, source in SAMPLE:
        top, n = os.path.realpath(os.path.join(ROOT, source)), 0
        for base, dirs, names in os.walk(top):
            dirs[:] = sorted(d for d in dirs if d != ".git" and not (base == top and d in SAMPLE_SKIP))
            for f in sorted(names):
                if f == ".gitignore":
                    continue
                full = os.path.join(base, f)
                with open(full, "rb") as h:
                    data = h.read()
                clean = blank_passwords(data)
                blanked += clean != data
                rel = os.path.relpath(full, top).replace(os.sep, "/")
                z.writestr("%s/%s/%s/%s" % (name, SAMPLE_AS, half, rel), clean, zipfile.ZIP_DEFLATED)
                n += 1
        counts.append(n)
    z.writestr("%s/%s/README.md" % (name, SAMPLE_AS), SAMPLE_README)
    return counts, blanked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "release"))
    ap.add_argument("--name")
    ap.add_argument("--oracle-sample", action="store_true",
                    help="add Oracle's SampleApp as sample-export/: not for a public release")
    a = ap.parse_args()
    for jar in JARS:
        if not os.path.isfile(os.path.join(ROOT, jar)):
            print("error: %s is missing: run ./build.sh first" % jar, file=sys.stderr)
            return 2
    for _, source in SAMPLE:
        if a.oracle_sample and not os.path.isdir(os.path.join(ROOT, source)):
            print("error: %s is missing: fetch the samples (README.md), or leave out --oracle-sample" % source,
                  file=sys.stderr)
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
        sample = ""
        if a.oracle_sample:
            (rpd, catalog), blanked = add_sample(z, name)
            sample = "   - sample-export: Oracle's SampleApp, a repository (MDS XML) and a Web Catalog.\n"
        z.writestr(name + "/START-HERE.md", START_HERE.format(name=name, date=today, commit=commit, sample=sample))
    print("release:  %s" % target)
    print("files:    %d tracked, %d jars, %d of the example export" % (len(files), len(JARS), n))
    if a.oracle_sample:
        print("sample:   %d of the repository, %d of the catalog, passwords blanked in %d" % (rpd, catalog, blanked))
    print("size:     %d bytes" % os.path.getsize(target))
    if dirty:
        print("warning:  the working tree has uncommitted changes; the zip holds them, not commit %s alone" % commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
