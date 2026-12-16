# Developer test: subject area "Sample Sales" (estate sampleapp)

Answer every question from the document alone: do not open the Knowledge Base, the Slice, the repository or the code.

Write the answers in a file of their own, one line per question, in this form:

```
Q1: <answer>
Q2: <answer>
```

- Write `not in the document` when the document does not give the answer.
- Write `not recorded` when the document says the export does not hold it.
- Copy a formula or SQL text exactly as the document gives it; it may continue on the lines below its `Q<n>:` line.
- Give a list as its items separated by semicolons, in the order the question asks for.

45 questions.

## Questions

Q1. Presentation table "Dim Offices", field "Company": when it is read through table source "SAMP_OFFICES_D" of logical table "Dim Offices", which database column does it come from?
   Answer as: the database table and column as TABLE.COLUMN; if the source computes it, the expression exactly.

Q2. Presentation table "Dim Time", field "Per Name Month": when it is read through table source "LTS Time Day" of logical table "Dim Time", which database column does it come from?
   Answer as: the database table and column as TABLE.COLUMN; if the source computes it, the expression exactly.

Q3. Presentation table "Dim Products", field "Lob Key": when it is read through table source "SAMP_PRODUCTS_D" of logical table "Dim Products", which database column does it come from?
   Answer as: the database table and column as TABLE.COLUMN; if the source computes it, the expression exactly.

Q4. Measure "Revenue (EUR)" of logical table "Fact Revenue": how is it aggregated by default, and does it have other aggregation rules (per dimension)?
   Answer as: the default aggregation function (for example SUM); if there are other rules, their functions after it, separated by semicolons.

Q5. Measure "Revenue" of logical table "Fact Target": how is it aggregated by default, and does it have other aggregation rules (per dimension)?
   Answer as: the default aggregation function (for example SUM); if there are other rules, their functions after it, separated by semicolons.

Q6. Measure "Revenue (INR)" of logical table "Fact Revenue": how is it aggregated by default, and does it have other aggregation rules (per dimension)?
   Answer as: the default aggregation function (for example SUM); if there are other rules, their functions after it, separated by semicolons.

Q7. Logical column "Preferred Currency" of logical table "Fact Revenue" is computed by a formula. What is the formula, exactly?
   Answer as: the formula exactly as the repository writes it.

Q8. Logical column "Prod Dsc (Translated)" of logical table "Dim Products" is computed by a formula. What is the formula, exactly?
   Answer as: the formula exactly as the repository writes it.

Q9. Table source "SAMP_PRODUCTS_D_TRANSLATION" of logical table "Dim Products (Translated)": what content filter (WHERE clause) does it apply?
   Answer as: the filter exactly, or "not recorded".

Q10. Table source "SAMP_TARGETS_F" of logical table "Fact Target": what content filter (WHERE clause) does it apply?
   Answer as: the filter exactly, or "not recorded".

Q11. Table source "SAMP_PRODUCTS_D" of logical table "Dim Products": what content filter (WHERE clause) does it apply?
   Answer as: the filter exactly, or "not recorded".

Q12. Table source "LTS Employee" of logical table "Dim Sales Rep": what is its level of detail (grain)?
   Answer as: the level-of-detail expression exactly, or "not recorded".

Q13. Table source "SAMP_PRODUCTS_D_TRANSLATION" of logical table "Dim Products (Translated)": what is its level of detail (grain)?
   Answer as: the level-of-detail expression exactly, or "not recorded".

Q14. Table source "SAMP_TARGETS_F" of logical table "Fact Target": what is its level of detail (grain)?
   Answer as: the level-of-detail expression exactly, or "not recorded".

Q15. Table source "LTS Employee" of logical table "Dim Sales Rep" reads several database tables. Which tables, in the source's order, and what is the type of each join between them?
   Answer as: the table names in order, then the join type of each join, separated by semicolons (for example TABLE_A; TABLE_B; Inner).

Q16. In the business model, logical tables "Fact Revenue" and "Dim Products" are joined. What is the join type, and the cardinality on the side of "Fact Revenue" and on the side of "Dim Products"?
   Answer as: join type; cardinality on the first table's side; cardinality on the second table's side (for example Inner; 0..1; 0..n).

Q17. In the business model, logical tables "Dim Sales Rep" and "Fact Revenue" are joined. What is the join type, and the cardinality on the side of "Dim Sales Rep" and on the side of "Fact Revenue"?
   Answer as: join type; cardinality on the first table's side; cardinality on the second table's side (for example Inner; 0..1; 0..n).

Q18. In the business model, logical tables "Dim Time" and "Fact Revenue" are joined. What is the join type, and the cardinality on the side of "Dim Time" and on the side of "Fact Revenue"?
   Answer as: join type; cardinality on the first table's side; cardinality on the second table's side (for example Inner; 0..1; 0..n).

Q19. Foreign key "EMP_PARENT_CHILD_FKey" of database table EMP_PARENT_CHILD points at EMPLOYEE. Which columns does it join, on each side?
   Answer as: pairs FROM_COLUMN = TO_COLUMN, in the key's order, separated by semicolons.

Q20. Foreign key "SAMP_REVENUE_F_FKey" of database table SAMP_REVENUE_F points at SAMP_TIME_MTH_D. Which columns does it join, on each side?
   Answer as: pairs FROM_COLUMN = TO_COLUMN, in the key's order, separated by semicolons.

Q21. Database tables FactCrossJoin and SAMP_OFFICES_D are joined by a complex join ("Complex Join"). What is its condition, exactly?
   Answer as: the join condition exactly.

Q22. Hierarchy (dimension) "Office Hierarchy": what are its levels, from the top (the grand total) down?
   Answer as: the level names in order, separated by semicolons.

Q23. Hierarchy (dimension) "Sales Rep Hierarchy": what are its levels, from the top (the grand total) down?
   Answer as: the level names in order, separated by semicolons.

Q24. Hierarchy (dimension) "Time Hierarchy": what are its levels, from the top (the grand total) down?
   Answer as: the level names in order, separated by semicolons.

Q25. Level "Detail" of hierarchy "Sales Rep Hierarchy": which logical column(s) make up its primary key?
   Answer as: the logical column names, separated by semicolons, or "not recorded".

Q26. Level "Line Of Business" of hierarchy "Products Hierararchy": which logical column(s) make up its primary key?
   Answer as: the logical column names, separated by semicolons, or "not recorded".

Q27. Level "Quarter" of hierarchy "Time Hierarchy": which logical column(s) make up its primary key?
   Answer as: the logical column names, separated by semicolons, or "not recorded".

Q28. Database table EMP_PARENT_CHILD is the relationship table of a parent-child hierarchy. Which of its columns hold the member, the parent, the distance and the leaf flag?
   Answer as: four column names in that order, separated by semicolons; "not recorded" for one the export does not name.

Q29. Session variable "PREFERRED_CURRENCY": what is its default value, exactly?
   Answer as: the default value exactly as the repository writes it, or "not recorded".

Q30. Session variable "PREFERRED_CURRENCY": what SQL does the initialization block that sets it run?
   Answer as: the SQL exactly, or "not recorded".

Q31. What row filter (a rule that limits the rows a user sees) applies to logical table "Fact Revenue"? Give it exactly.
   Answer as: the filter exactly, or "not recorded".

Q32. What row filter (a rule that limits the rows a user sees) applies to logical table "Dim Offices"? Give it exactly.
   Answer as: the filter exactly, or "not recorded".

Q33. What row filter (a rule that limits the rows a user sees) applies to logical table "Dim Sales Rep"? Give it exactly.
   Answer as: the filter exactly, or "not recorded".

Q34. Which permissions are granted on presentation column "Fact Target"."Revenue", and to which role?
   Answer as: each as PERMISSION: ROLE (for example read: Sales Role), separated by semicolons.

Q35. Which permissions are granted on presentation column "Fact Target"."Units", and to which role?
   Answer as: each as PERMISSION: ROLE (for example read: Sales Role), separated by semicolons.

Q36. Database column SAMP_TARGETS_F.PROD_KEY: what are its data type and precision?
   Answer as: TYPE; PRECISION (for example VARCHAR; 40), with "not recorded" for a part the export does not give.

Q37. Database column SAMP_TIME_MTH_D.PER_NAME_YEAR: what are its data type and precision?
   Answer as: TYPE; PRECISION (for example VARCHAR; 40), with "not recorded" for a part the export does not give.

Q38. Database column SAMP_OFFICES_D.OFFICE_KEY: what are its data type and precision?
   Answer as: TYPE; PRECISION (for example VARCHAR; 40), with "not recorded" for a part the export does not give.

Q39. Database column FactCrossJoin.Preserve: is it nullable, as the repository records it?
   Answer as: true, false, or "not recorded".

Q40. Database column EMPLOYEE.EMP_NAME: is it nullable, as the repository records it?
   Answer as: true, false, or "not recorded".

Q41. Database column SAMP_REVENUE_F.ORDER_TYPE: is it nullable, as the repository records it?
   Answer as: true, false, or "not recorded".

Q42. Database table SAMP_REVENUE_A_YR: which columns make up its key?
   Answer as: the column names, separated by semicolons, or "not recorded".

Q43. Database table SAMP_REVENUE_A_MTH: which columns make up its key?
   Answer as: the column names, separated by semicolons, or "not recorded".

Q44. Database table SAMP_TIME_DAY_D: which columns make up its key?
   Answer as: the column names, separated by semicolons, or "not recorded".

Q45. Database table FactCrossJoin is a query kept in the repository. What SQL does it run for database type "DefaultMulDB", exactly?
   Answer as: the SQL exactly.
