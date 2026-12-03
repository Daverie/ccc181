# SkewerQ: Week 3 Report

## 1. Title details

| | |
| --- | --- |
| **App** | SkewerQ |
| **Setting** | Mika's skewer stall at a weekend night market |
| **Name** | [FULL NAME] |
| **Student ID** | [STUDENT ID] |
| **Section** | [SECTION] |
| **Date** | 4 December 2026 |
| **Pull request** | [PASTE PULL REQUEST LINK] (branch `feature/week3-interface`) |

## 2. Personas

Full details are in [`personas.md`](personas.md).

**Paolo, the person waiting.** A 21-year-old student ordering from his phone in a loud, crowded market, with one hand holding a drink.
> "I don't mind waiting. I just hate not knowing if they forgot me."

Top tasks: pick items and place an order (FR-01, FR-02), check status (FR-03), see people ahead and the wait (FR-04), notice "ready" (FR-05), check the total (FR-06).

**Lyn, the staff member.** A 34-year-old cook and cashier at the grill, using a phone or the counter laptop with wet hands.
> "When ten people order at once, the slips get mixed up and I'm guessing who came first."

Top tasks: see active orders oldest first (FR-07), read special requests (FR-08), move an order forward in one tap (FR-09), mark an item sold out (FR-10).

## 3. Screens

| Screen | Phone | Laptop |
| --- | --- | --- |
| **Join** | ![Join on a phone](screenshots/join-phone.png) | ![Join on a laptop](screenshots/join-laptop.png) |
| **My place** | ![My place on a phone](screenshots/myplace-phone.png) | ![My place on a laptop](screenshots/myplace-laptop.png) |
| **Staff** | ![Staff on a phone](screenshots/staff-phone.png) | ![Staff on a laptop](screenshots/staff-laptop.png) |

- **Join:** Paolo places an order here, covering FR-01 and FR-02.
- **My place:** Paolo reads his number, status and position here, covering FR-03 to FR-06.
- **Staff:** Lyn runs the kitchen queue here, covering FR-07 to FR-10. FR-11 (cancel or reopen from the staff side) is planned, not built.

## 4. Design decisions

1. **The order number is the biggest thing on My place, with no buttons near it.** Paolo pulls out his phone for two seconds at a time, in glare and noise, so his number and status must be readable at a glance (Paolo rule 2). The order number is the page's single `<h1>`, and the position sentence sits directly under the status badge.
2. **Quantities use − / + steppers and a running total.** My wireframe review found that plain "0" boxes were small, needed a keypad and showed no cost, which broke Paolo's rule about large tap targets. The steppers are 44 px high and the total shows before he taps **Place order**.
3. **The staff table keeps the oldest order first and every button at least 44 px, with the special request in its own box.** Lyn guesses who came first when slips pile up and cannot read small text with wet hands (Lyn rules 1, 2 and 3). I also added a **★ Still to cook** count per menu item, so she can see how many of each item to put on the grill.

## 5. Self-review

The full review is in [`feedback.md`](feedback.md). The main problem on each screen, and what happened to it:

| Screen | Problem found | Change | Status |
| --- | --- | --- | --- |
| Join | Quantity boxes were small, needed typing, and had no running cost (error prevention). | − / + steppers at 44 px and a running total. Wording changed to "Orders in line" and "order number", and the Kitchen link was removed from customer pages. | Built |
| My place | Nothing showed whether the auto-updating status was still current on weak signal (visibility of system status). | An "Updated" time and a "No connection" message. | Built |
| Staff | Identical buttons and a reloading list could make Lyn advance the wrong order (error prevention). | Order numbers in the button labels, an undo toast, 16 px card gaps, and a Sold out tab on phones. | Only partly built. Buttons have the order number in their screen-reader labels, and the table is built, but the undo toast and the Sold out tab are still only in the wireframes. |

## 6. Accessibility

| Screen | Lighthouse before | Lighthouse after |
| --- | --- | --- |
| Join | 96 |
| My place | 95 |
| Staff | 100 |

Screenshots are in [`screenshots/`](screenshots/), and the full notes are in [`accessibility.md`](accessibility.md).

The most important fix was colour contrast. My place and Staff each had text just under the 4.5:1 minimum: the unselected status steps at 4.49:1 and the grey outline buttons at 4.12:1. I darkened both to a dark indigo (6.1:1 and 7.7:1). I also stopped the staff page from reloading while a control has keyboard focus, because a reload would send a keyboard user back to the top of the page.

## 7. Usability test

Full notes are in [`usability-test.md`](usability-test.md).

## 8. Reflection

The hardest part was keeping three things in step: the wireframes, the personas and the running app. After the self-review I redesigned the screens, but the app lagged behind, and some of the changes (the undo toast and the Sold out tab) never reached the code. I also lost time to a Jinja trap. `ticket.items` and `errors.items` quietly resolve to the dictionary's `.items()` method, so I had to switch to `ticket["items"]` in two places.

In Week 4, when orders move into a database:
- **Order numbers:** they will come from the database instead of a counter in memory. The "Orders in line" count and "people ahead" should become queries, not list loops.
- **Items:** they will need their own table, so each order line can point to a menu item, as it now does with `service_id`.
- **Sold-out toggles:** they will be saved, so they survive a restart.
- **Staff actions:** "Start next order" must stay safe when two people click at once.
- **Statuses:** `cancelled` and `no-show` will become real values in the table.
- **Empty states and errors:** I will check them again, because a failed save can now fail for new reasons.

## 9. Declaration

I used **Claude (Anthropic)** for:

- writing and revising the Flask code, templates, CSS and JavaScript

I ran and checked the results myself. Outside sources: the Bootstrap 5.3 documentation and the Week 2 and Week 3 course materials.
