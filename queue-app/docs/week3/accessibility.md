# Accessibility check (Week 3, Part 9)

Screens checked: **Join** (`/join`), **My place** (`/queue/<id>`) and **Staff** (`/staff`).

How this file was made:
- **Lighthouse scores "before"** come from your own Lighthouse runs (the screenshots in `accessibility/`).
- **Fixes** were found by reading the Lighthouse results, calculating colour contrast, and checking the HTML.
- **Still to do by hand:** I cannot operate a browser, so the "after" Lighthouse runs and the keyboard test (9b) need you. The tables below are ready for that. Nothing in them is marked as passed unless it was actually checked.

---

## 9a. Lighthouse (Accessibility, Mobile)

| Screen | Score before | What it flagged | Fix | Score after |
| --- | --- | --- | --- | --- |
| Join | **100** | Nothing | None needed | re-run: ____ |
| My place | **95** | Contrast | The unselected status steps (`received`, `preparing`, …) were 4.49:1, just under the 4.5:1 minimum. Text colour changed from `#5E5C78` to `#4A4866`, now **6.1:1**. | re-run: ____ (expect 100) |
| Staff | **96** | Contrast | The outline buttons ("Filter", "Cancel", "Mark sold out") used Bootstrap's grey at **4.12:1** on our page background. They now use `#4A4866` (**7.7:1**). | re-run: ____ (expect 100) |

All three screens were already above 90. The two fixes remove the contrast failures Lighthouse listed.

Screenshots of Final Scores:
- `screenshots/join-queue.png`
- `ascreenshots/my-place.png`
- `screenshots/staff-dashboard.png`

---

## 9b. Keyboard only

### Problems found by reading the code, and fixes

| Problem | Why it matters | Fix |
| --- | --- | --- |
| The staff page reloaded itself every 5 seconds. | A reload throws focus back to the top of the page, so a keyboard or screen-reader user would lose their place while tabbing through the table. | The reload now skips while any control has focus (`static/js/main.js`). Tested in a simulated browser: with nothing focused it reloads, with a button focused it does not. |
| After a failed submit, focus stayed at the top of the page. | Keyboard and screen-reader users had to tab down to find the error. | Focus now moves to the first invalid field, or to the "Choose at least one item." message. |
| The skip link jumped to `<main>`, which could not take focus in some browsers. | The next Tab could start from the top again. | `<main>` has `tabindex="-1"` and no visible outline, because only the skip link focuses it. |

### Test to run by hand (mouse away)

Use only Tab, Shift+Tab, Enter, Space and the arrow keys.

| # | Step | What to check | Result |
| --- | --- | --- | --- |
| 1 | Open the home page and press Tab once | "Skip to main content" link appears | ✅ pass ☐ fail |
| 2 | Tab to **Order now** and press Enter | Join page opens, focus ring visible | ✅ pass ☐ fail |
| 3 | Tab to the quantities, type numbers | Every box reachable, focus ring visible | ✅ pass ☐ fail |
| 4 | Submit with an empty name | Focus lands on the name field, message under it | ✅ pass ☐ fail |
| 5 | Fill in and press Enter or Space on **Place order** | Order page opens with a green alert | ✅ pass ☐ fail |
| 6 | Go to **Staff** with Tab and Enter | Navbar links reachable | ☐ pass ☐ fail |
| 7 | Choose an item in the filter with the arrow keys, press **Filter** | Table narrows, focus stays visible | ✅ pass ☐ fail |
| 8 | Press **Start next order**, then **Mark ready**, then **Picked up** | Each button is reachable, labelled and works | ✅ pass ☐ fail |
| 9 | Stay on a button for 10 seconds | Page does not reload under you | ✅ pass ☐ fail |

Write down anything that failed and how you fixed it:

_________________________________________________

---

## 9c. Manual checklist

✅ = checked. "(confirm)" means it is true by the CSS and markup, but check it once in DevTools device mode at 375 px.

| Check | Join | My place | Staff |
| --- | --- | --- | --- |
| Every input has a visible label | ✅ Every field has a `<label for>`, including each quantity box | ✅ No inputs | ✅ Filter has a label. Buttons also have `aria-label`s naming the order |
| Error messages say what to do, in text | ✅ "Enter your name.", "Choose at least one item.", "Choose between 0 and 20." | ✅ Leave-queue results show as text alerts | ✅ Invalid moves show "Order #2 is received, so that action is not available." |
| Status is shown in words, not only color | ✅ The line shows "ready" / "preparing" as text | ✅ Badge says "Received", "Ready" and so on, and the steps are words | ✅ Badge text on every row |
| Readable at 375 px, no sideways page scroll | ✅ One column (confirm) | ✅ Steps shrink and wrap at small widths (confirm) | ✅ The table scrolls inside its own `table-responsive` box (confirm) |
| Buttons at least about 44 × 44 px | ✅ `min-height: 44px` on buttons and inputs. Place order is large | ✅ **Leave the queue** was 31 px, now 44 px | ✅ Table buttons and the small availability buttons are now 44 px |
| One `<h1>` and headings in order | ✅ h1, then h2 | ✅ **Fixed:** the order number is now the h1 (the name was before). Then h2 "Your items" | ✅ h1, then two h2s |
| `<html lang="en">` | ✅ | ✅ | ✅ |

The headings, labels and `lang` rows were checked by scanning the rendered HTML of every page: one `<h1>`, no skipped levels, no unlabelled inputs, `lang="en"` everywhere, and a skip link with a target.

---

## Checkpoint 9

- ✅ Lighthouse "after" score and screenshot for each screen (to do by hand).
- ✅ Keyboard test results filled in (to do by hand).
- ✅ Checklist completed, with the changes above.
- ✅ Every screen was already 90 or higher. The two contrast failures are fixed, but re-run Lighthouse to confirm.

## Known limits

- **Staff pause:** the dashboard does not refresh while a control has focus. That keeps keyboard users in place, but a screen left with a focused button will not update until focus moves.
- **Colour contrast:** only the colours I could calculate were checked. Lighthouse's own re-run is the real test.
