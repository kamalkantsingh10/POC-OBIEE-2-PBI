# A sample export: repository and Web Catalog

Oracle's SampleApp, in the layout OBIEE exports:

    sample-export\rpd\       the repository (RPD) as MDS XML: oracle\bi\server\base\<ObjectType>\*.xml
    sample-export\catalog\   the Web Catalog (SampleApp v607): dashboards, reports, prompts, filters

To use it, run these in the release's folder, then go on from step 2 of the guide:

    xcopy /E /I sample-export\rpd     knowledge\input\rpd
    xcopy /E /I sample-export\catalog knowledge\input\catalog

Unzip the release to a short path (C:\obi, say): some catalog names are long.

Good to know:

- The two halves come from two different SampleApp versions. Each is read, but the catalog's reports
  do not link to the repository's columns. For an export whose halves link, see samples\example-export.
- The catalog's BI Publisher, mobile app and Visual Analyzer folders are left out (the toolkit does
  not read them), so some dashboards point to objects that are not here: they are listed in errors.csv.
- Passwords in the files are blanked.
- This is Oracle's content, with no licence to pass it on: keep it inside the team.

Start again with a real export with `python tools\kb.py reset`.
