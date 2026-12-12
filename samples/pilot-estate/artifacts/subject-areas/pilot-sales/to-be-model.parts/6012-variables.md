### Values set per user or for the whole system

#### PILOT_VIEWER_REGION
Kind as recorded: a session variable (a value per user, set at login) [kb:pilot-estate::var::PILOT_VIEWER_REGION]. Default value, exactly: `'All Regions'` [kb:pilot-estate::var::PILOT_VIEWER_REGION].
Set by the init block "Pilot Viewer Region" (session: true, enabled: true, refresh period: 0). Its query, exactly as extracted [kb:pilot-estate::var::init.Pilot Viewer Region]:

```
SELECT REGION_NAME
FROM PILOT_DW.W_REGION_ACCESS
WHERE VIEWER_KEY = VALUEOF(NQ_SESSION.USER)
```

The table PILOT_DW.W_REGION_ACCESS that this query reads is not among the database tables of this subject area (as-is document, question Q2).
Used by: S01 (the row filter on the source of Fact Sales) and the content filter of the source of Fact Sales. Both wait for Q2, which decides how the value is set per user.
As-is: section "Values set per user or for the whole system".
DAX: none until Q2 is answered.

Names used inside VALUEOF(...) that the repository does not define: ROLES and USER. They are used by name, not defined in the repository: ROLES in S01 and in the content filter of the source of Fact Sales; USER in the init block above. Whether OBIEE sets them itself or outside the repository is as-is document, question Q3.
