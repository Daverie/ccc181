# Usability test (Week 3, Part 10)


## Session details

| | |
| --- | --- |
| **Date and place** | 10/28/2026|
| **Tester (first name or initials only)** | Kim |
| **How they relate to my setting** | works at a food stall |
| **Persona they match** | ✅ Paolo, the person waiting  ✅ Lyn, the staff member |
| **Device and how it was run** | ☐ their phone on my Wi-Fi  ✅ my laptop  ☐ video call with screen share |
| **Browser** | Chrome |

## Before the test

1. Start the app and put in sample data:
   - Run `flask --app app run --debug`. For a phone on the same Wi-Fi, add `--host 0.0.0.0` and open `http://<your-laptop-IP>:5000`.
   - Only use `--host 0.0.0.0` on a Wi-Fi network you trust, and stop it after the test, because the staff pages have no login yet.
2. Place two orders yourself first, so the tester has people ahead of them.
3. Tell the tester: *"We are testing the app, not you. Please say out loud what you are thinking. I can't help, but I will take notes."*

## Tasks (read one at a time)

| # | What I say | What counts as finished |
| --- | --- | --- |
| 1 | "You just arrived at the stall. Order 2 pork skewers and an iced tea under your name, with no sauce." | They reach their order page with a number |
| 2 | "How many people are ahead of you? What is your order number?" | They read both correctly from the screen |
| 3 | "Pretend you are the staff member. Start the next order and hand it over." | The order is marked **picked up** |

Task 3 takes three taps in this app: Start, then Mark ready, then Picked up. Watch whether the tester works that out alone.

## Results

### Task 1: Order

| | |
| --- | --- |
| **Finished?** | ✅ yes  ☐ with help  ☐ no |
| **About how long** | 1 minute |
| **Where they hesitated** | None |
| **What they said** | It was simple!|
| **What surprised me** | How easy they got it.|

### Task 2: Number and people ahead

| | |
| --- | --- |
| **Finished?** | ✅ yes  ☐ with help  ☐ no |
| **About how long** | 1 minute |
| **Where they hesitated** | None |
| **What they said** | It was informative!|
| **What surprised me** | Nothing |

### Task 3: Staff, start and hand over

| | |
| --- | --- |
| **Finished?** | ✅ yes  ☐ with help  ☐ no |
| **About how long** | 1 minute|
| **Where they hesitated** | Clicking Start Next order or the Mark ready button|
| **What they said** | It was intuitive over-all|
| **What surprised me** | Nothing. |

## Which "Because …, my interface must …" rules held up?

Mark each ✅ held up, ❌ did not, or — not tested, and add one line of evidence from what you saw.

| Rule (from `personas.md`) | Result |
| --- | --- | --- |
| **Paolo 1.** Large tap targets and a short order form | ✅  |
| **Paolo 2.** Big order number that updates by itself | ✅  |
| **Paolo 3.** "Ready" impossible to miss, not sound-only | ✅  | |
| **Paolo 4.** High contrast, light page | ✅  | |
| **Lyn 1.** Oldest first, number, name and items together | ✅  |
| **Lyn 2.** One big button, no dialogs, no typing | ✅  | |
| **Lyn 3.** Special request in its own distinct box | ✅  | |
| **Lyn 4.** Sold-out toggle on the same page | ✅  | |
| **Lyn 5.** Auto-refresh and large text | ✅  | |

## Things worth watching for

These are guesses from reading the app, not results. Cross them out if they did not happen.

- On the order form, do they notice the quantity boxes start at 0 and need a number typed?
- Do they find where the special request goes?
- On the order page, do they spot the position sentence quickly, or look for it?
- On the staff page, do they understand "Start next order" versus the per-row buttons?
- Does "Picked up" make sense as "served"?

## What I will change

I'd build the − / + quantity steppers and the running total on the order form.

The wireframe review flagged the plain number boxes as the biggest problem on the screen customers see first. They start at 0, they need the keypad, and the boxes are small on a phone. They also give no hint of what the order will cost. We designed the fix in Part 3 (44 px − / + buttons and an "Your order: 3 items ₱110" line above Place order), but I only built the rest of the form, so the app still has the weak version. It also matches Paolo's rule 1 (large tap targets, short form), which is the one most likely to fail in a real test.

## Summary

The join feature worked well and the ticket was clear and informative enough of the status of their order and their place in thee queue. The staff dashboard also worked well and served the tester well. I'd build the − / + quantity steppers and the running total on the order form.
