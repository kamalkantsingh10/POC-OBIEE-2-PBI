## Values set per user or for the whole system

The repository defines one variable that this subject area uses: PILOT_VIEWER_REGION [kb:pilot-estate::var::PILOT_VIEWER_REGION]. It is a session variable, a value set per user at login. Its default value is `'All Regions'` [kb:pilot-estate::var::PILOT_VIEWER_REGION]. It is set by the init block "Pilot Viewer Region", which is enabled, is a session block, and has a refresh period of 0 [kb:pilot-estate::var::init.Pilot Viewer Region]. The query of that init block, exactly as extracted, is:

```
SELECT REGION_NAME
FROM PILOT_DW.W_REGION_ACCESS
WHERE VIEWER_KEY = VALUEOF(NQ_SESSION.USER)
```

[kb:pilot-estate::var::init.Pilot Viewer Region] This query reads the table PILOT_DW.W_REGION_ACCESS, which is not one of the four database tables of this subject area (the four database tables of this subject area are described in their own sections). What a user receives in the variable at run time is not recorded: open question Q2.

### Names used but not defined in the repository

The expressions, filters and queries of this subject area name the following inside VALUEOF(...). Each is listed with whether the repository defines it and where it is used. A name the repository does not define can be a value the server sets itself, or one set outside the repository; the repository does not say which. Its status is therefore stated as "used by name, not defined in the repository".

| Name | Defined in the repository | Used in | Evidence |
|---|---|---|---|
| PILOT_VIEWER_REGION | yes, see above | security rule on W_SALES_F; table source W_SALES_F | no row identifier |
| ROLES | no: used by name, not defined in the repository | security rule on W_SALES_F; table source W_SALES_F | no row identifier |
| USER | no: used by name, not defined in the repository | init block "Pilot Viewer Region" | no row identifier |

Whether ROLES and USER are set by OBIEE itself or by something outside the repository is not recorded: open question Q3.
