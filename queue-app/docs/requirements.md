# SkewerQ requirements

**Setting:** Mika's skewer stall at a weekend night market, in the evening dinner rush
**People who wait:** Customers such as Paolo, a student ordering from his phone ([`docs/week3/personas.md`](week3/personas.md))
**People who serve:** The stall crew, such as Lyn, a cook and cashier ([`docs/week3/personas.md`](week3/personas.md))

**Problem statement:** A customer at a crowded night-market stall needs a way to see where their order stands without standing at the counter, because they cannot tell whether the stall has their order, so they hover, keep asking, or walk away and miss their food.

*This statement comes from the personas. The Week 3 usability test is not done yet, so update it if a real tester shows something different.*

This is a living document. IDs are never reused or renumbered. A dropped requirement is marked **Dropped**.

## Functional requirements

★ marks a requirement specific to this setting. **Stores data?** is Yes if the app must remember something after the server restarts.

| ID | Requirement | Priority | Stores data? | Status |
| --- | --- | --- | --- | --- |
| FR-01 | A customer can see the menu with prices and which items are sold out. | Must | Yes | Built (Week 4), in PostgreSQL; API this week |
| FR-02 | A customer can place an order with their name, items and quantities, and an optional special request, and get an order number. | Must | Yes | Built (Week 4), in PostgreSQL; API this week |
| FR-03 | A customer can see their order's status (received, preparing, ready, picked up) on their own phone without asking anyone. | Must | Yes | Built (Week 3); API this week |
| FR-04 | A customer can see how many people are ahead of them and a rough wait. | Must | Yes | Built (Week 3); API this week |
| FR-05 | A customer sees an unmistakable "ready" message when their order is ready. | Should | No | Built (Week 3) |
| FR-06 | A customer can see their items and total before they pay at the counter. | Should | Yes | Built (Week 3) |
| FR-07 | A staff member can see active orders, oldest first. | Must | Yes | Built (Week 3); API this week |
| FR-08 ★ | A staff member can see each order's special request, such as "no sauce". | Should | Yes | Built (Week 3); API this week |
| FR-09 | A staff member can move an order to its next status in one tap, or start the next waiting order. | Must | Yes | Built (Week 3); API this week |
| FR-10 ★ | A staff member can mark a menu item sold out or available, and customers can no longer order a sold-out item. | Should | Yes | Built (Week 4), in PostgreSQL; API this week |
| FR-11 | A staff member can cancel an active order. | Could | Yes | Built (Week 3); API this week |
| FR-12 | A customer can leave the line before their order is started. | Should | Yes | Built (Week 3); API this week |
| FR-13 | A customer can get a text message when their order is ready. | Won't (this semester) | Yes | Later |
| FR-14 ★ | A staff member can see how many of each menu item are still to cook. | Should | No | Built (Week 3); API this week |
| FR-15 ★ | A staff member can mark a ready order as a no-show when nobody collects it. | Should | Yes | Built (Week 3); API this week |
| FR-16 ★ | A staff member can filter the queue to orders that contain one menu item. | Could | No | Built (Week 3) |
| FR-17 | A staff member can add a menu item, rename it and change its price. | Should | Yes | Built (Week 4); API this week |
| FR-18 | A staff member can see, for each night, the number of orders, the busiest hour and the most popular items. | Could | Yes | This week |
| FR-19 | Only signed-in staff can use the staff pages. | Should | Yes | Later |
| FR-20 | A staff member can undo their last status change within 5 seconds. | Could | Yes | Later |
| FR-21 | A staff member can permanently delete an order made by mistake, such as a test order, after a confirmation. | Could | Yes | Built (Week 4); API this week |
| FR-22 | A staff member can switch a menu item off the menu, and it no longer appears on the order form but stays on past orders. | Should | Yes | Built (Week 4); API this week |

## Non-functional requirements

| ID | Requirement | Category | Priority | Status |
| --- | --- | --- | --- | --- |
| NFR-01 | No order is lost when the server or the database restarts. | Reliability | Must | Built (Week 4): orders are in PostgreSQL. Confirm with the restart test in `week4/persistence.md` |
| NFR-02 | Two customers can never get the same order number, even if they order at the same moment. | Data integrity | Must | Built (Week 4): `UNIQUE (night_id, order_no)` plus a row lock. Tested with 16 simultaneous orders |
| NFR-03 | A status change made by staff appears on the customer's page within 10 seconds, without a reload. | Performance | Must | Built (Week 3) |
| NFR-04 | My place loads in under 2 seconds on mobile data. | Performance | Should | Not measured yet |
| NFR-05 | Every screen scores 90 or higher in the Lighthouse accessibility check. | Accessibility | Must | Built (Week 3): 100, 95 and 96 before the contrast fixes. Re-run to confirm |
| NFR-06 | Every button and input is at least 44 px high, and no page scrolls sideways at 375 px wide. | Usability | Must | Built (Week 3). Confirm in DevTools |
| NFR-07 | The app stores only a customer's first name and their order, with no email, phone number or password. | Privacy | Must | Built (Week 3) |
| NFR-08 | No password or secret key is stored in the repository. | Security | Must | Not met yet: a development secret key is written in `app.py` |
| NFR-09 | Pressing Place order twice, or submitting the same form twice, never creates two orders. | Data integrity | Should | Built (Week 4): the button is disabled in the browser, and `orders.submit_token` is UNIQUE in the database |

## MVP

**MVP:** FR-01, FR-02, FR-03, FR-04, FR-07 and FR-09, with NFR-01 and NFR-02 (now met by the database). This is the smallest version that still solves the problem: a customer can order and see where they stand, and the crew can work through the orders in turn. Without any one of these, either the customer cannot see their order or the crew cannot move it along.

**Out of scope:**
- **Online payments:** customers pay at the counter, which avoids payment fees and rules.
- **Customer accounts, emails and phone numbers:** they add privacy duties and are not needed for a one-evening order. That also rules out text messages (FR-13).
- **More than one stall, and delivery:** the semester project serves a single stall.

## Check with a real person

Show this list to one person who waits or serves (not a CCC181 classmate) for about 10 minutes, and ask:
1. Is anything missing that you would need?
2. Is anything here wrong, or not important to you?
3. Which three matter most to you?

| Who (role only) | What they said | What I changed |
| --- | --- | --- |
| [TO FILL: for example, stall owner or regular customer] | [TO FILL] | [TO FILL] |
