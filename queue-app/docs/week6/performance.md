# Performance: Indexes and EXPLAIN ANALYZE (Week 6, Part 6)

## Query tested

The kitchen queue (`WAITING_LIST` and `active_orders`) filters `orders` to active statuses (`'received'`, `'preparing'`, `'ready'`) and orders them by `created_at, id`:

```sql
EXPLAIN ANALYZE
SELECT id, order_no, customer_name, status, created_at
FROM orders
WHERE status IN ('received', 'preparing', 'ready')
ORDER BY created_at, id;

**OUTPUT**

```sql

Gather Merge  (cost=5358.37..5560.42 rows=1757 width=36) (actual time=44.986..50.538 rows=2918 loops=1)
   Workers Planned: 1
   Workers Launched: 1
   ->  Sort  (cost=4358.36..4362.75 rows=1757 width=36) (actual time=40.502..40.719 rows=1459 loops=2)
         Sort Key: created_at, id
         Sort Method: quicksort  Memory: 148kB
         Worker 0:  Sort Method: quicksort  Memory: 108kB
         ->  Parallel Seq Scan on orders  (cost=0.00..4263.66 rows=1757 width=36) (actual time=0.036..38.768 rows=1459 loops=2)
               Filter: ((status)::text = ANY ('{received,preparing,ready}'::text[]))
               Rows Removed by Filter: 98542
 Planning Time: 0.619 ms
 Execution Time: 50.879 ms
(12 rows)

After:

Sort  (cost=3056.82..3064.28 rows=2987 width=36) (actual time=4.623..4.823 rows=2918 loops=1)
   Sort Key: created_at, id
   Sort Method: quicksort  Memory: 256kB
   ->  Bitmap Heap Scan on orders  (cost=71.62..2884.40 rows=2987 width=36) (actual time=0.618..3.625 rows=2918 loops=1)
         Recheck Cond: ((status)::text = ANY ('{received,preparing,ready}'::text[]))
         Heap Blocks: exact=1752
         ->  Bitmap Index Scan on ix_orders_active_queue  (cost=0.00..70.87 rows=2987 width=0) (actual time=0.352..0.353 rows=2918 loops=1)
 Planning Time: 0.781 ms
 Execution Time: 4.982 ms
(9 rows)