# Start here

This is a release of the OBIEE to Power BI migration toolkit: ready to run, nothing to build.

You need Java 11 or later and Python 3.8 or later, nothing else. The jars are in build\.

1. Read docs\how-to-execute-the-workflow.md: the steps from the OBIEE export to sign-off.
2. Read docs\agents.md: the four AI agents (Kattappa, Sivagami, Bhallaladeva, Baahubali) and their menus.
   They run in Claude Code (.claude\) or GitHub Copilot (.github\agents\, .agents\).
3. To try it without a real export:
   - sample-export: Oracle's SampleApp, a repository (MDS XML) and a Web Catalog.
   - samples\example-export: a tiny hand-made export whose repository and catalog link to each other.
   Each has a README that says how.
   The other folders of samples\ hold what earlier runs wrote (as-is documents, designs, test plans,
   a pilot build): examples of each output, to read, not inputs.

Release: obiee-to-pbi-2026-12-16-7ceabe0, made 2026-12-16 from commit 7ceabe0.
