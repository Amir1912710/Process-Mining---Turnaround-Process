import sqlite3
import os


def validate_ocel2_database(db_path: str):
    """
    Executes all 24 validation constraints for OCEL 2.0 SQLite databases.
    """
    if not os.path.exists(db_path):
        print(f"Error: Database '{db_path}' not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print(f"{'=' * 60}\nStarting OCEL 2.0 Validation for: {db_path}\n{'=' * 60}")

    queries = [
        {
            "id": 1, "desc": "Existence of the type-independent tables",
            "query": """SELECT Count(*)
                        FROM sqlite_master
                        WHERE type = 'table'
                          AND tbl_name IN
                              ('event_map_type', 'object_map_type', 'event', 'object', 'event_object',
                               'object_object');""",
            "expected_type": "scalar", "expected_val": 6
        },
        {
            "id": 2.1, "desc": "Existence of the object type tables (Part 1)",
            "query": """SELECT Count(*)
                        FROM (SELECT a.ocel_type_map, b.tbl_name
                              FROM (SELECT ocel_type_map
                                    FROM object_map_type) a
                                       LEFT OUTER JOIN (SELECT tbl_name
                                                        FROM sqlite_master
                                                        WHERE type = 'table'
                                                          AND tbl_name LIKE 'object_%') b
                                                       ON b.tbl_name = 'object_' || a.ocel_type_map
                              WHERE b.tbl_name IS NULL);""",
            "expected_type": "scalar", "expected_val": 0
        },
        {
            "id": 2.2, "desc": "Correspondence with the object types in object_map_type (Part 2)",
            "query": """SELECT Count(*)
                        FROM (SELECT a.ocel_type_map, b.tbl_name
                              FROM (SELECT tbl_name
                                    FROM sqlite_master
                                    WHERE type = 'table'
                                      AND tbl_name LIKE
                                          'object_%') b
                                       LEFT OUTER JOIN (SELECT ocel_type_map
                                                        FROM object_map_type) a
                                                       ON b.tbl_name = 'object_' || a.ocel_type_map
                              WHERE a.ocel_type_map IS NULL);""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 3.1, "desc": "Existence of the event type tables (Part 1)",
            "query": """SELECT Count(*)
                        FROM (SELECT a.ocel_type_map, b.tbl_name
                              FROM (SELECT ocel_type_map
                                    FROM event_map_type) a
                                       LEFT OUTER JOIN (SELECT tbl_name
                                                        FROM sqlite_master
                                                        WHERE type = 'table'
                                                          AND tbl_name LIKE 'event_%') b
                                                       ON b.tbl_name = 'event_' || a.ocel_type_map
                              WHERE b.tbl_name IS NULL);""",
            "expected_type": "scalar", "expected_val": 0
        },
        {
            "id": 3.2, "desc": "Correspondence with the event types in event_map_type (Part 2)",
            "query": """SELECT Count(*)
                        FROM (SELECT a.ocel_type_map, b.tbl_name
                              FROM (SELECT tbl_name
                                    FROM sqlite_master
                                    WHERE type = 'table'
                                      AND tbl_name LIKE
                                          'event_%') b
                                       LEFT OUTER JOIN (SELECT ocel_type_map
                                                        FROM event_map_type) a
                                                       ON b.tbl_name = 'event_' || a.ocel_type_map
                              WHERE a.ocel_type_map IS NULL);""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 4, "desc": "Existence of the ocel_type column",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.tbl_name IN ('object_map_type',
                                                   'event_map_type', 'event', 'object')
                                AND m.type = 'table'
                                AND p.name = 'ocel_type');""",
            "expected_type": "scalar", "expected_val": 4
        },
        {
            "id": 5, "desc": "Existence of the ocel_type_map column",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.tbl_name IN ('object_map_type',
                                                   'event_map_type')
                                AND m.type = 'table'
                                AND p.name = 'ocel_type_map');""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 6, "desc": "Existence of the ocel_id column",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.tbl_name IN ('event', 'object')
                                AND m.type = 'table'
                                AND p.name = 'ocel_id');""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 7, "desc": "Existence of the ocel_qualifier column",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_mdaster m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.tbl_name IN ('event_object',
                                                   'object_object')
                                AND m.type = 'table'
                                AND p.name = 'ocel_qualifier');""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 8, "desc": "Existence of the ocel_event_id and ocel_object_id columns",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.tbl_name = 'event_object'
                                AND m.type = 'table'
                                AND p.name IN ('ocel_event_id', 'ocel_object_id'));""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 9, "desc": "Existence of the ocel_source_id and ocel_target_id columns",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.tbl_name = 'object_object'
                                AND m.type = 'table'
                                AND p.name IN ('ocel_source_id', 'ocel_target_id'));""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 10, "desc": "Existence of the ocel_id column for all object type specific tables",
            "query": """SELECT m.tbl_name, Count(*)
                        FROM sqlite_master m
                                 JOIN object_map_type ty
                                      on m.tbl_name = 'object_' || ty.ocel_type_map
                                 JOIN
                             pragma_table_info(m.tbl_name) p
                        WHERE m.type = 'table'
                          AND p.name =
                              'ocel_id'
                        GROUP BY m.tbl_name;""",
            "expected_type": "all_rows_equal", "expected_val": 1
        },
        {
            "id": 11, "desc": "Existence of the ocel_id column for all event type specific tables",
            "query": """SELECT m.tbl_name, Count(*)
                        FROM sqlite_master m
                                 JOIN event_map_type ty
                                      on m.tbl_name = 'event_' || ty.ocel_type_map
                                 JOIN
                             pragma_table_info(m.tbl_name) p
                        WHERE m.type = 'table'
                          AND p.name =
                              'ocel_id'
                        GROUP BY m.tbl_name;""",
            "expected_type": "all_rows_equal", "expected_val": 1
        },
        {
            "id": 12, "desc": "Existence and type of the ocel_time column for all object type specific tables",
            "query": """SELECT m.tbl_name, Count(*)
                        FROM sqlite_master m
                                 JOIN object_map_type ty
                                      on m.tbl_name = 'object_' || ty.ocel_type_map
                                 JOIN
                             pragma_table_info(m.tbl_name) p
                        WHERE m.type = 'table'
                          AND p.name =
                              'ocel_time'
                          AND p.type = 'TIMESTAMP'
                        GROUP BY m.tbl_name;""",
            "expected_type": "all_rows_equal", "expected_val": 1
        },
        {
            "id": 13, "desc": "Existence and type of the ocel_time column for all event type specific tables",
            "query": """SELECT m.tbl_name, Count(*)
                        FROM sqlite_master m
                                 JOIN event_map_type ty
                                      on m.tbl_name = 'event_' || ty.ocel_type_map
                                 JOIN
                             pragma_table_info(m.tbl_name) p
                        WHERE m.type = 'table'
                          AND p.name =
                              'ocel_time'
                          AND p.type = 'TIMESTAMP'
                        GROUP BY m.tbl_name;""",
            "expected_type": "all_rows_equal", "expected_val": 1
        },
        {
            "id": 14, "desc": "Primary key object_map_type and event_map_type tables",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.type = 'table'
                                AND m.tbl_name
                                  IN ('object_map_type', 'event_map_type')
                                AND p.name = 'ocel_type'
                                AND p.pk > 0);""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 15, "desc": "Primary key object and event tables",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.type = 'table'
                                AND m.tbl_name
                                  IN ('object', 'event')
                                AND p.name = 'ocel_id'
                                AND p.pk > 0);""",
            "expected_type": "scalar", "expected_val": 2
        },
        {
            "id": 16, "desc": "Primary keys event_object table",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.type = 'table'
                                AND m.tbl_name =
                                    'event_object'
                                AND p.name IN ('ocel_event_id', 'ocel_object_id',
                                               'ocel_qualifier')
                                AND p.pk > 0);""",
            "expected_type": "scalar", "expected_val": 3
        },
        {
            "id": 17, "desc": "Primary keys object_object table",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM sqlite_master m
                                       JOIN
                                   pragma_table_info(m.tbl_name) p
                              WHERE m.type = 'table'
                                AND m.tbl_name =
                                    'object_object'
                                AND p.name IN ('ocel_source_id', 'ocel_target_id',
                                               'ocel_qualifier')
                                AND p.pk > 0);""",
            "expected_type": "scalar", "expected_val": 3
        },
        {
            "id": 18, "desc": "Primary key event type specific table",
            "query": """SELECT m.tbl_name, sum(p.pk)
                        FROM sqlite_master m
                                 JOIN event_map_type ty on m.tbl_name = 'event_' || ty.ocel_type_map
                                 JOIN
                             pragma_table_info(m.tbl_name) p
                        WHERE m.type = 'table'
                          AND p.name =
                              'ocel_id'
                        GROUP BY m.tbl_name;""",
            "expected_type": "all_rows_equal", "expected_val": 1
        },
        {
            "id": 19, "desc": "Foreign key event table",
            "query": """SELECT Count(*)
                        FROM (SELECT *
                              from pragma_foreign_key_list('event') p
                              WHERE p."table" = 'event_map_type'
                                AND p."from" = 'ocel_type'
                                AND p."to" = 'ocel_type');""",
            "expected_type": "scalar", "expected_val": 1
        },
        {
            "id": 20, "desc": "Foreign key object table",
            "query": """SELECT Count(*)
                        FROM (SELECT *
                              from pragma_foreign_key_list('object') p
                              WHERE p."table" = 'object_map_type'
                                AND p."from" = 'ocel_type'
                                AND p."to" = 'ocel_type');""",
            "expected_type": "scalar", "expected_val": 1
        },
        {
            "id": 21.1, "desc": "Foreign keys event_object table (Event)",
            "query": """SELECT Count(*)
                        FROM (SELECT *
                              from pragma_foreign_key_list('event_object') p
                              WHERE p."table" = 'event'
                                AND p."from" = 'ocel_event_id'
                                AND p."to" = 'ocel_id');""",
            "expected_type": "scalar", "expected_val": 1
        },
        {
            "id": 21.2, "desc": "Foreign keys event_object table (Object)",
            "query": """SELECT Count(*)
                        FROM (SELECT *
                              from pragma_foreign_key_list('event_object') p
                              WHERE p."table" = 'object'
                                AND p."from" = 'ocel_object_id'
                                AND p."to" = 'ocel_id');""",
            "expected_type": "scalar", "expected_val": 1
        },
        {
            "id": 22.1, "desc": "Foreign key object_object table (Source)",
            "query": """SELECT Count(*)
                        FROM (SELECT *
                              from pragma_foreign_key_list('object_object') p
                              WHERE p."table" = 'object'
                                AND p."from" = 'ocel_source_id'
                                AND p."to" = 'ocel_id');""",
            "expected_type": "scalar", "expected_val": 1
        },
        {
            "id": 22.2, "desc": "Foreign key object_object table (Target)",
            "query": """SELECT Count(*)
                        FROM (SELECT *
                              from pragma_foreign_key_list('object_object') p
                              WHERE p."table" = 'object'
                                AND p."from" = 'ocel_target_id'
                                AND p."to" = 'ocel_id');""",
            "expected_type": "scalar", "expected_val": 1
        },
        {
            "id": 23, "desc": "Foreign key event type specific tables",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM (SELECT tbl_name
                                    FROM sqlite_master
                                    WHERE type = 'table') m
                                       JOIN event_map_type ty on
                                  m.tbl_name = 'event_' || ty.ocel_type_map
                                       LEFT OUTER JOIN
                                   pragma_foreign_key_list(m.tbl_name) p ON p."table" = 'event' AND p."from"
                                       = 'ocel_id' AND p."to" = 'ocel_id'
                              WHERE p."table" IS NULL);""",
            "expected_type": "scalar", "expected_val": 0
        },
        {
            "id": 24, "desc": "Foreign key object type specific tables",
            "query": """SELECT Count(*)
                        FROM (SELECT m.tbl_name, p.*
                              FROM (SELECT tbl_name
                                    FROM sqlite_master
                                    WHERE type = 'table') m
                                       JOIN object_map_type ty on
                                  m.tbl_name = 'object_' || ty.ocel_type_map
                                       LEFT OUTER JOIN
                                   pragma_foreign_key_list(m.tbl_name) p ON p."table" = 'object' AND p."from"
                                       = 'ocel_id' AND p."to" = 'ocel_id'
                              WHERE p."table" IS NULL);""",
            "expected_type": "scalar", "expected_val": 0
        }
    ]

    passed_count = 0
    failed_queries = []

    for q in queries:
        try:
            cursor.execute(q["query"])
            results = cursor.fetchall()
            passed = True

            if q["expected_type"] == "scalar":
                val = results[0][0] if results else None
                if val != q["expected_val"]:
                    passed = False

            elif q["expected_type"] == "all_rows_equal":
                for row in results:
                    if row[1] != q["expected_val"]:
                        passed = False
                        break

            status = "PASS" if passed else f"FAIL (Got: {results}, Expected: {q['expected_val']})"
            print(f"[{q['id']:>4}] {status} | {q['desc']}")

            if passed:
                passed_count += 1
            else:
                failed_queries.append(q)

        except Exception as e:
            print(f"[{q['id']:>4}] ERROR | {q['desc']}\n       > {e}")
            failed_queries.append(q)

    print(f"\n{'=' * 60}\nResult: {passed_count} of {len(queries)} constraints passed.\n{'=' * 60}")

    if failed_queries:
        print("Failed constraints:")
        for q in failed_queries:
            print(f" - [{q['id']}] {q['desc']}")

    conn.close()


if __name__ == "__main__":
    TARGET_DATABASE = os.path.join("..", "data", "mc_ocel.sqlite")
    validate_ocel2_database(TARGET_DATABASE)