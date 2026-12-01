# Wireframe review (Week 3, Part 3)

I reviewed the six wireframes as if they were someone else's, using the two personas from `personas.md`: **Paolo** (person waiting) and **Lyn** (staff member). Wireframes were then updated, and the revised versions are in `docs/week3/wireframes/` (titles end in "revised").

Rules I checked against (from the personas):

- **Paolo 1:** large tap targets and a short form.
- **Paolo 2:** big order number that updates by itself.
- **Paolo 3:** impossible-to-miss ready state, not sound-only.
- **Paolo 4:** high contrast, light page.
- **Lyn 1:** oldest first, number, name and items together.
- **Lyn 2:** one big button, no dialogs or typing.
- **Lyn 3:** special request in a distinct box.
- **Lyn 4:** sold-out toggle on the same page.
- **Lyn 5:** auto-refresh and large text.

---

## Screen 1: Join (Order, `/`)

| Question | Phone | Laptop |
| --- | --- | --- |
| 1. Knows what to do in 5 s? | Yes: heading, then a menu with prices. | Yes: same, and the line is beside the form. |
| 2. Status visible where needed? | Partly: the line is at the bottom, below the button. | Yes: the line is in a right column. |
| 3. Words match the setting? | No: "queue" and "ticket" are not what people say. They say "line" and "order number". | Same problem. |
| 4. Staff's most frequent action easy? | Not applicable (customer screen). | Not applicable. |
| 5. Phone shows the most important thing first? | Yes: menu first. | Not applicable. |
| 6. Rules followed / broken | Followed: Paolo 4. **Broken (original): Paolo 1.** The quantity boxes were 34 px high, but my own legend claimed 44 px. | Same. |

**Works well:** sold-out items are crossed out with a "Sold out" badge in place of the quantity control. Paolo sees that squid is gone before he tries to order it, which is visibility of status.

**Problem:** quantity was a small bare "0" box that needs the keypad, and nothing showed what the order would cost. One hand holds a drink, so Paolo can mistype a quantity and not notice until he pays. Principle: **error prevention** (and it broke Paolo rule 1).

**Change:** replaced the boxes with − / + steppers whose buttons are 44 px high, added a running total ("Your order: 3 items ₱110") above **Place order**, and noted that the button stays grey until there is a name and at least one item. Also changed the wording to match the setting (**match with the real world**): "Now in the queue" is now "Orders in line", and "ticket" is now "order number". I removed the Kitchen link from the customer header, because Paolo never needs it, and moved staff to a small "Staff" link in the footer.

---

## Screen 2: My place (`/queue/18`)

| Question | Phone | Laptop |
| --- | --- | --- |
| 1. Knows what to do in 5 s? | Yes: there is nothing to do except read #18 and the status. | Yes. |
| 2. Status visible where needed? | Yes: pill directly under #18. But no sign of how fresh it is. | Same. |
| 3. Words match the setting? | "Ticket" was used in the route label. Now "order #18". "Counter" matches how the stall talks. | Same. |
| 4. Staff's most frequent action easy? | Not applicable. | Not applicable. |
| 5. Phone shows the most important thing first? | Yes: #18 is the largest element. | Yes: left column, top. |
| 6. Rules followed / broken | Followed: Paolo 2, 3, 4. **Weak spot:** the ready banner sat far below the position box, so the ready state was less prominent than Paolo 3 demands. | Same. |

**Works well:** the order number is the largest thing on the page and there are no buttons, so Paolo can read it in two seconds in glare and cannot tap anything by accident.

**Problem:** the page refreshes itself over weak mobile data, but nothing tells Paolo if the update stopped. A frozen "preparing" looks the same as a live one, so he could stand at the counter for something that was ready ten minutes ago. Principle: **visibility of system status**.

**Change:** added a line under the status, "Updated just now · refreshes every 5 s", and a dashed offline state ("No signal. Last update 8:14 pm"). I also changed the ready state so the READY banner **replaces the position box** in the same high spot instead of appearing lower down. Phone and laptop both changed.

---

## Screen 3: Kitchen (`/staff`)

| Question | Phone | Laptop |
| --- | --- | --- |
| 1. Knows what to do in 5 s? | Yes: the oldest order is first and has one big button. | Yes. |
| 2. Status visible where needed? | Yes: pill on each card, and the button names the next step. | Same. |
| 3. Words match the setting? | "Mark picked up" matches what the customer page says, so the wording is consistent. "Staff view" replaces "Order / Kitchen". | Same. |
| 4. Staff's most frequent action easiest to reach? | Yes: full-width button at the bottom of every card, in thumb reach. | Yes: same place on every card. |
| 5. Phone shows the most important thing first? | Yes: oldest order and its note. | Not applicable. |
| 6. Rules followed / broken | Followed: Lyn 1, 2, 3. **Broken (original): Lyn 4 on phone.** The sold-out list sat below every order card, so in a rush she would scroll past nine cards. | Followed: Lyn 4, the sold-out panel is always visible. |

**Works well:** the special request has its own thick box and the main action is one large button at the bottom of each card. Lyn can see "no sauce" and advance the order without reading anything else, even with wet hands.

**Problem:** every card has an identical full-width button, and the page reloads every 5 seconds. If a new order pushes the list down just as she taps, she advances the wrong order, and there is no way back. Principle: **error prevention**, and also **recognition rather than recall**, since the button doesn't say which order it will change.

**Change:**
- The buttons now name the order ("Mark #14 preparing").
- An **Undo** toast shows for 5 seconds after each tap, with no confirmation dialog, so Lyn rule 2 still holds.
- There is 16 px between cards.
- On the phone, availability moved to a **Sold out** tab next to **Orders (3)**, one tap away instead of below nine cards.
- On the laptop, the sold-out panel stays visible and gets the undo toast beneath it.

---

## What I kept and why

- **Two-column layout on laptop.** It matches how Paolo and Lyn each work on a wider screen.
- **Cancel (planned) stays dashed.** FR-11 is not built yet, and the link stays small and far from the main button so it cannot be hit by accident.
- **Wording in the app still says "ticket" and "queue".** The wireframes now say "order number" and "line". I will update `templates/` and `app.py` copy when I start Part 4, so the app matches the wireframes.

## Note on how this review was done

I could not step away for an hour, so I did a fresh read of the personas and the frames instead. If your instructor expects a real break, redo this pass after one and see whether you find different problems.
