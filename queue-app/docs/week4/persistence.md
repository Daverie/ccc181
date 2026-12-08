# Persistence (Week 4, Part 11)

This checks NFR-01 (no order is lost when the server or the database restarts) and shows that the migrations can rebuild the database on any computer.

## 11a. The restart test

I did these steps in order. Screenshots are in `screenshots/`.

**Query used for the before-and-after comparison** (one row per order, with its items):

```sql
SELECT o.id, o.order_no, o.customer_name, o.status, m.name AS item, oi.quantity, o.created_at
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN menu_items m ON m.id = oi.menu_item_id
ORDER BY o.id, m.id;
```

| Step | What I did | Result |
| --- | --- | --- |
| 1 | Placed 5 orders across 4 different menu items. Started one and marked it picked up. Let one customer leave the line. | SUCCESS |
| 2 📷 | Screenshot of the staff dashboard, and the query above in psql | ![Dashboard before](screenshots/before-dashboard.png) ![psql before](screenshots/query-before.png) |
| 3 | Pressed `Ctrl+C` to stop Flask. Ran `docker compose down`, then `docker compose ps` | SUCCESS |
| 4 | Ran `docker compose up -d`, waited for `docker compose ps` to say **healthy**, then started Flask again with `flask --app app run --debug` | SUCCESS |
| 5 📷 | The same dashboard and the same query | ![Dashboard after](screenshots/after-dashboard.png) ![psql after](screenshots/query-after.png) |

**Did every order, status and time stay exactly the same?** YES

**NFR-01 (no order lost on restart):** PASSED

Tip for an exact comparison: save both outputs and compare the files.

```
docker compose exec db psql -U skewerq -c "SELECT o.id, o.order_no, o.customer_name, o.status, m.name AS item, oi.quantity, o.created_at FROM orders o JOIN order_items oi ON oi.order_id = o.id JOIN menu_items m ON m.id = oi.menu_item_id ORDER BY o.id, m.id;" > before.txt
```

Run it again after the restart with `> after.txt`, then compare with `fc before.txt after.txt` on Windows (or `diff before.txt after.txt`). Do not commit those two files.

Why the data survives: `docker compose down` removes the container, but the named volume `pgdata` keeps the database files, so the new container opens the same data.

## 11b. Rebuild from scratch

This deletes all the data, so I did it only after 11a.

```
docker compose down -v
docker compose up -d
docker compose ps
flask --app app db upgrade
flask --app app seed
```

| Check | Result |
| --- | --- |
| `docker compose ps` says healthy | YES |
| `flask --app app db upgrade` ran both migrations without an error | YES |
| `flask --app app seed` printed "Menu items are ready." | YES |
| The order form lists the menu items | YES |
| I could place an order | YES |

**Overall:** Rebuild yielded a persistent database.

Pre-check done while writing this: in a throwaway PostgreSQL 16, I dropped the database, recreated it empty, and ran only the two migrations and `seed`. The tables and menu were created, the order form listed all four items, and an order could be placed. Please repeat it on your own Docker database.

From now on, use plain `docker compose down` every day. `down -v` deletes your data.
