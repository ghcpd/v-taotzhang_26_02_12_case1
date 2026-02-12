"""
Test script for MySQL UNIQUE KEY constraint parsing with index type specification.
This test validates that CREATE TABLE statements with UNIQUE KEY constraints
can properly handle index type specifications like BTREE or HASH.
"""

import sys
import os
# Add the basecode directory to the path
basecode_path = os.path.join(os.path.dirname(__file__), '..', 'basecode')
sys.path.insert(0, basecode_path)

import sqlglot
from sqlglot.errors import ParseError


def test_unique_key_with_index_type():
    """Test parsing UNIQUE KEY with USING BTREE/HASH in MySQL."""
    
    print("Testing MySQL UNIQUE KEY constraint with index type specification...")
    print("=" * 70)
    
    # Test cases: SQL statements that should parse correctly
    test_cases = [
        # Basic UNIQUE KEY with USING BTREE
        (
            "CREATE TABLE foo (a BIGINT, UNIQUE KEY (a) USING BTREE)",
            "UNIQUE KEY with USING BTREE"
        ),
        # UNIQUE KEY with USING HASH  
        (
            "CREATE TABLE bar (id INT, UNIQUE KEY (id) USING HASH)",
            "UNIQUE KEY with USING HASH"
        ),
        # Named UNIQUE KEY with USING BTREE
        (
            "CREATE TABLE baz (col VARCHAR(50), UNIQUE KEY idx_col (col) USING BTREE)",
            "Named UNIQUE KEY with USING BTREE"
        ),
        # Multiple columns in UNIQUE KEY with index type
        (
            "CREATE TABLE multi (a INT, b INT, UNIQUE KEY (a, b) USING BTREE)",
            "Multi-column UNIQUE KEY with USING BTREE"
        ),
    ]
    
    all_passed = True
    
    for sql, description in test_cases:
        print(f"\nTest: {description}")
        print(f"SQL: {sql}")
        
        try:
            result = sqlglot.parse_one(sql, read="mysql")
            print(f"Result: PASSED - Parsed successfully")
            print(f"AST type: {type(result).__name__}")
        except ParseError as e:
            print(f"Result: FAILED - ParseError: {e}")
            all_passed = False
        except Exception as e:
            print(f"Result: FAILED - Unexpected error: {type(e).__name__}: {e}")
            all_passed = False
    
    print("\n" + "=" * 70)
    
    # Also verify that regular INDEX with USING BTREE still works (regression test)
    print("\nRegression test: Regular INDEX with USING BTREE")
    try:
        result = sqlglot.parse_one(
            "CREATE TABLE test (a INT, INDEX (a) USING BTREE)", 
            read="mysql"
        )
        print("Result: PASSED - Regular INDEX still works")
    except Exception as e:
        print(f"Result: FAILED - {e}")
        all_passed = False
    
    print("\n" + "=" * 70)
    
    if all_passed:
        print("\nAll tests PASSED!")
        return 0
    else:
        print("\nSome tests FAILED!")
        return 1


if __name__ == "__main__":
    exit_code = test_unique_key_with_index_type()
    sys.exit(exit_code)
