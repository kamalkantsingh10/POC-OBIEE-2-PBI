# An example export

A small, hand-made OBIEE estate (one subject area, two tables) whose repository and Web Catalog belong
together: its reports link to its subject area, which a real sample from two systems never does. It is
for trying the steps without a real export: the Knowledge Base, the subject area, the table lineage,
the gold names, the stocktake, and the AI steps on its one subject area. It has reports but no
dashboard, so the dashboard steps have nothing to work on.

To use it, copy both folders into the input folder and go on from step 2 of the guide:

    xcopy /E /I samples\example-export\rpd     knowledge\input\rpd
    xcopy /E /I samples\example-export\catalog knowledge\input\catalog

Start again with a real export with `python tools\kb.py reset`.
