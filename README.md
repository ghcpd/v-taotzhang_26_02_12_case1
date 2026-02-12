# Fix: MySQL UNIQUE KEY parsing with index type

What I changed

- MySQL parser: accept `USING <type>` and index options for `UNIQUE KEY` column constraints (e.g. `UNIQUE KEY (a) USING BTREE`).
  - Implemented `MySQL.Parser._parse_unique` to consume an optional index `USING` clause and standard index options.
- AST: `UniqueColumnConstraint` now records `type` and `options` so `USING` and index options are preserved in the parse tree.
- Generator: `UNIQUE` column constraints now render `USING` and index options when present.

Why

Some valid MySQL statements like `CREATE TABLE t (a INT, UNIQUE KEY (a) USING BTREE)` were raising parse errors. The change allows those statements to be parsed without breaking existing behavior.

Tests

- Added/verified behavior via the provided `test_unique_constraint.py` script.
- All existing functionality preserved; generator changes are backwards-compatible.

Notes

- The parser change is MySQL-specific and does not affect other dialects.
- The AST now preserves index `USING` for `UNIQUE` constraints; the SQL generator will include it on output if present.
