# Concurrency (Week 6, Part 5)

## Two-terminal `psql` test

### 1. `FOR UPDATE` (blocking)

In Terminal 1, I started a transaction and locked the oldest `received` order:

```sql
BEGIN;
SELECT id, order_no FROM orders WHERE status = 'received' ORDER BY created_at, id LIMIT 1 FOR UPDATE;

Terminal 1 Output:
skewerq=# BEGIN;
BEGIN
skewerq=*# SELECT id, order_no FROM orders WHERE status = 'received' ORDER BY created_at, id LIMIT 1 FOR UPDATE;
 id | order_no
----+----------
  1 |        1
(1 row)
s
skewerq=*# COMMIT
skewerq-*# COMMIT;
ERROR:  syntax error at or near "COMMIT"
LINE 2: COMMIT;
        ^
skewerq=!# COMMIT;
ROLLBACK
skewerq=#

Terminal 2 Output:
skewerq=# BEGIN;
BEGIN
skewerq=*# SELECT id, order_no FROM orders WHERE status = 'received' ORDER BY created_at, id LIMIT 1 FOR UPDATE;
 id | order_no
----+----------
  1 |        1
(1 row)

skewerq=*# COMMIT
skewerq-*# COMMIT;
ERROR:  syntax error at or near "COMMIT"
LINE 2: COMMIT;
        ^
skewerq=!# COMMIT;
ROLLBACK
skewerq=#