MySQL UNIQUE KEY parser fix

What I changed
- Added support in the MySQL parser to correctly parse table-level UNIQUE KEY/INDEX constraints that include an index type (e.g., USING BTREE, USING HASH) and other index options.
- The MySQL parser now distinguishes between two cases:
  - Named/unnamed UNIQUE KEY/INDEX with index-specific options (USING, COMMENT, VISIBLE/INVISIBLE, ENGINE_ATTRIBUTE, etc.) -> parsed as an IndexColumnConstraint (keeps index options available in the AST).
  - Simple UNIQUE KEY/INDEX without index-specific options -> parsed as a UniqueColumnConstraint (keeps the previous output style used by the MySQL generator: `UNIQUE name (cols)`).
- Added serializer logic in the MySQL generator so that UNIQUE constraints are rendered as `UNIQUE (...)` rather than `UNIQUE INDEX (...)` when appropriate.
- Added unit tests for the new behavior under `basecode/tests/dialects/test_mysql.py`.

Why this change
- Previously, queries such as:
  CREATE TABLE foo (a BIGINT, UNIQUE KEY (a) USING BTREE)
  failed to parse under the MySQL dialect (ParseError: Expecting )). Regular INDEX with USING parsed correctly, but UNIQUE KEY did not. The fix allows valid MySQL statements to be parsed and represented in the AST (preserving index options where provided), and ensures SQL is still serialized back in the expected normalized form.

Testing performed
- Ran the provided reproduction script: `python testcase/test_unique_constraint.py` (passed).
- Ran the MySQL dialect unit tests: `python -m pytest basecode/tests/dialects/test_mysql.py` (all tests passed).

Notes
- I tried running the entire test suite, but full test execution in this environment triggers external dependencies (e.g., PySpark) that are not available. The change is limited to MySQL parser/generator and covered by the dialect test suite.

If you want, I can add additional test cases (e.g., mixed column-level and table-level constraint combinations) or update changelog entries.
