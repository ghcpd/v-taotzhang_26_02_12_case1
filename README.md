# Fix for MySQL UNIQUE KEY and INDEX Parsing with Index Type Specifications

## Problem
MySQL CREATE TABLE statements with UNIQUE KEY or INDEX constraints that include index type specifications (e.g., `USING BTREE` or `USING HASH`) were failing to parse in sqlglot. The parser would throw a `ParseError` saying "Expecting )" when encountering these valid MySQL syntaxes.

## Examples of Failing Cases
- `CREATE TABLE foo (a BIGINT, UNIQUE KEY (a) USING BTREE)`
- `CREATE TABLE foo (a BIGINT, INDEX (a) USING BTREE)`
- `CREATE TABLE foo (a BIGINT, INDEX USING BTREE (a))` (different order)

## Root Cause
The issue was in the `_parse_index_constraint` method in `sqlglot/dialects/mysql.py`. The parser was expecting the `USING` clause to appear before the column list in all cases, but MySQL allows the `USING` clause to appear either before or after the column specifications.

The original code parsed the index type (`type_`) before parsing the column expressions, which worked for cases like `INDEX USING BTREE (a)` but failed for `UNIQUE KEY (a) USING BTREE`.

## Solution
Modified the `_parse_index_constraint` method to handle both syntaxes:

1. Try to parse `USING` before the column list
2. Parse the column list
3. If `USING` wasn't found before, try to parse it after the column list

This allows the parser to handle both `INDEX USING BTREE (columns)` and `INDEX (columns) USING BTREE` syntaxes.

## Changes Made
- **File**: `sqlglot/dialects/mysql.py`
- **Method**: `_parse_index_constraint`
- **Change**: Added logic to parse `USING` clause in both positions (before and after column list)

## Testing
- All existing MySQL dialect tests pass
- New test cases for UNIQUE KEY and INDEX with `USING` specifications now parse correctly
- Regression testing confirms existing functionality is preserved

## Validation
Run the test script to verify the fix:
```bash
cd testcase
python test_unique_constraint.py
```

All tests should pass, including the regression test for regular INDEX functionality.