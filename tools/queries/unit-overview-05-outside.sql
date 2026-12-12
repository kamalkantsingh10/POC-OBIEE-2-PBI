-- name: unit-overview-05-outside
-- purpose: Estate-wide items that are not in this subject area's database (counts from the manifest; no row identifier). No unit describes them and they need not be covered: tell the reader they exist.
-- parameters: none
-- kind: unit overview
-- order: 50
SELECT (SELECT value FROM manifest WHERE key = 'not_in_slice:permissions_without_target') AS "object permissions whose target was not recorded",
       (SELECT value FROM manifest WHERE key = 'not_in_slice:role_privileges') AS "role privileges of packages that no permission here goes through",
       (SELECT value FROM manifest WHERE key = 'not_in_slice:init_blocks') AS "init blocks that set no variable used here",
       (SELECT value FROM manifest WHERE key = 'not_in_slice:variables') AS "variables that no expression here names"
