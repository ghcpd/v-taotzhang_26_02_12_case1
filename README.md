# MySQL UNIQUE KEY Constraint Fix

## Problem

MySQL CREATE TABLE statements with UNIQUE KEY constraints that included index type specifications (e.g., `USING BTREE` or `USING HASH`) were failing to parse with the error:
```
ParseError: Expecting ). Line 1, Col: 48.
```

Valid MySQL syntax that failed:
```sql
CREATE TABLE foo (a BIGINT, UNIQUE KEY (a) USING BTREE)
CREATE TABLE bar (id INT, UNIQUE KEY (id) USING HASH)  
CREATE TABLE baz (col VARCHAR(50), UNIQUE KEY idx_col (col) USING BTREE)
```

The issue was specific to UNIQUE KEY/INDEX constraints. Regular INDEX constraints with USING clauses worked fine.

## Root Cause

The base parser's `_parse_unique()` method in [parser.py](basecode/sqlglot/parser.py) did not handle the `USING` clause that can appear after the column specification in MySQL UNIQUE constraints.

When parsing `UNIQUE KEY (a) USING BTREE`:
1. The parser matched the UNIQUE token
2. Called `_parse_unique()` which matched KEY and parsed the schema `(a)`
3. The parser then encountered USING, but `_parse_unique()` had already returned without handling it
4. This caused "Expecting )" error since the parser expected the column schema to end

## Solution

Added MySQL dialect-specific constraint parsing for UNIQUE constraints in [sqlglot/dialects/mysql.py](basecode/sqlglot/dialects/mysql.py):

1. **Added override in CONSTRAINT_PARSERS**: Updated MySQL's `CONSTRAINT_PARSERS` dictionary to call a new `_parse_unique_constraint()` method instead of the base parser's `_parse_unique()`:
   ```python
   "UNIQUE": lambda self: self._parse_unique_constraint(),
   ```

2. **Implemented `_parse_unique_constraint()` method**: This new method handles:
   - Optional `KEY` or `INDEX` keyword matching
   - Optional constraint name parsing
   - Column schema parsing with `(column_list)`
   - **USING clause parsing** for index types (BTREE, HASH, etc.)
   - Proper preservation of the constraint name in the schema

The method signature:
```python
def _parse_unique_constraint(self) -> exp.UniqueColumnConstraint:
    """Parse UNIQUE [KEY|INDEX] constraint with optional USING clause."""
```

## Changes Made

### File: [basecode/sqlglot/dialects/mysql.py](basecode/sqlglot/dialects/mysql.py)

**Change 1: Updated CONSTRAINT_PARSERS (around line 321)**
- Added `"UNIQUE": lambda self: self._parse_unique_constraint(),` to override base parser behavior

**Change 2: Added new method (around line 385)**
- Added `_parse_unique_constraint()` method that properly handles UNIQUE constraints with USING clauses

## Testing

All test cases now pass:

✅ `CREATE TABLE foo (a BIGINT, UNIQUE KEY (a) USING BTREE)`
✅ `CREATE TABLE bar (id INT, UNIQUE KEY (id) USING HASH)`
✅ `CREATE TABLE baz (col VARCHAR(50), UNIQUE KEY idx_col (col) USING BTREE)`
✅ `CREATE TABLE multi (a INT, b INT, UNIQUE KEY (a, b) USING BTREE)`
✅ Regular INDEX constraints with USING clause still work (regression test)

All existing MySQL dialect tests continue to pass:
- 30/30 MySQL dialect tests passed
- No regressions in existing functionality

## Verification

Run the test script:
```bash
cd basecode
python ../testcase/test_unique_constraint.py
```

Or run the full MySQL test suite:
```bash
python -m pytest tests/dialects/test_mysql.py -v
```

## MySQL Syntax Support

The fix now supports all valid MySQL UNIQUE constraint syntax variations:
- `UNIQUE (cols)`
- `UNIQUE KEY (cols)`
- `UNIQUE INDEX (cols)`
- `UNIQUE KEY name (cols)`
- `UNIQUE INDEX name (cols)`
- `UNIQUE [KEY|INDEX] (cols) USING BTREE|HASH`
- `UNIQUE [KEY|INDEX] name (cols) USING BTREE|HASH`

Both single and multi-column UNIQUE constraints are supported.
