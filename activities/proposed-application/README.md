# Proposed Application: SkewerQ

| | |
|---|---|
| **Student name** | [TO FILL: Last name, First name] |
| **Section** | [TO FILL: Section] |
| **GitHub username** | [TO FILL: username] |
| **Date submitted** | [TO FILL: YYYY-MM-DD] |

---

## 1. Problem Statement

### 1.1 Background

Mika runs a small skewer and drink stall at a weekend night market, with a crew of two. During the dinner rush more than 30 people crowd her counter at once. Orders go onto paper slips and names are shouted over loud music. Customers cannot tell whether their order was written down, so they keep asking "is mine ready?", and some wander off and miss their food. Mika also finds out an item has run out only after a customer has already paid for it. [TO FILL: one sentence on how you came across this problem.]

### 1.2 Evidence from research

> **Not done yet.** The template asks for what I actually observed or heard, so I have not filled this table with invented findings. The background above is a scenario I wrote for the project. Replace each row with real notes before submitting.

| Method | Who / where | Key finding |
|---|---|---|
| Interview | [TO FILL: a customer at a night market or food stall] | [TO FILL: what they said or did] |
| Interview | [TO FILL: a stall owner or crew member] | [TO FILL] |
| Observation | [TO FILL: a stall at its busiest time, with date and time] | [TO FILL: for example how orders are taken, called out and handed over] |
| Document review | [TO FILL: for example a paper slip, order pad or stall menu] | [TO FILL] |

### 1.3 Point-of-view (POV) statement

**A person waiting at a crowded night-market food stall** needs **to know when their order is ready without standing at the counter** because **they cannot see whether the stall has their order, so they hover, ask repeatedly, or walk away and miss it** (*insight to confirm with the research above*).

### 1.4 "How might we…?" question

How might we let a customer in a loud, crowded market see where their order stands, while the crew keeps working without being interrupted?

### 1.5 Self-check

- [x] Names a real user group (customers at a stall, and the stall crew)
- [x] States a need, not a feature
- [ ] Rests on an insight from research (waiting on the research in 1.2)
- [x] Is narrow enough to act on and open enough to allow different ideas

---

## 2. Target-User Profile

### 2.1 Primary persona

*Paolo is fictional. He is built from my project scenario, not from real interviews, and should be revised once the research in 1.2 is done. The full persona is in `docs/week3/personas.md`.*

| | |
|---|---|
| **Name, age** | Paolo, 21 |
| **Role / background** | 3rd-year IT student who comes to the market with classmates after his last class on Fridays and eats at the stall about twice a month |
| **Goals** | Order quickly without pushing to the counter. Know when his food will be ready so he can walk around meanwhile. Get the right order, with "extra spicy" remembered |
| **Frustrations / pain points** | Names shouted over the music, so he can miss his call. Crowds at the counter asking "is mine ready?". No way to tell whether his order was written down |
| **Context of use** | Mid-range Android phone, held in one hand while the other holds a drink. Loud, crowded, bright string lights, weak signal and limited prepaid data |
| **Accessibility considerations** | One hand busy, so large tap targets. Noise, so a sound alone is not enough. Glare, so high contrast. Weak data, so light pages. No account or app install |
| **Current workaround** | Stands near the counter and listens for his name, or asks the crew whether his order is ready |

A secondary persona, **Lyn** (34, cook and cashier, wet hands, phone propped at the grill), is described in the same file.

### 2.2 User groups and stakeholders

| Group | Who | Relationship to the app |
|---|---|---|
| Primary users | Customers waiting for food, such as Paolo | Place an order from their phone and watch its status and position |
| Secondary users | Stall crew, such as Lyn | See the queue oldest first, move orders forward in one tap, and mark items sold out |
| Stakeholders | Mika (owner), market organizers | Mika wants no lost slips and control of the menu. Organizers may care about less crowding at counters, but are not designed for |

### 2.3 Organizational needs

The "organization" here is the stall.

- **Cheap and simple:** no hardware to buy, no customer app to install, and nothing the crew must learn in the middle of a rush.
- **Control of the menu:** the owner and crew can mark items sold out and keep prices correct.
- **Data privacy (RA 10173):** the app asks only for a first name and the order. It does not ask for an email or phone number. Orders should not be kept longer than needed.
- **Staff pages need protection:** the staff pages are open to anyone for now. Staff login is planned for a later week.
- **Where needs conflict:** customers want to see their status, but the crew must not be interrupted. The app answers customers' questions on their phones so they stop asking at the counter. Speed also conflicts with accuracy, so orders are checked on the server but forms stay short.

---

## 3. Proposed Application

### 3.1 Concept

SkewerQ is a small web app that replaces paper slips and shouting. A customer scans a QR code at the stall, picks items, enters a name and gets an order number. Their phone shows the number, status (received, preparing, ready, picked up) and how many people are ahead, and updates by itself. The crew uses a kitchen page that lists orders oldest first, moves each one forward with one tap, and marks items sold out.

### 3.2 Value proposition

For **customers at a busy night-market food stall** who **need to know when their order is ready without crowding the counter**, **SkewerQ** is a **mobile-friendly web order tracker** that **shows each customer's number, status and place in line on their own phone**. Unlike **paper slips and shouted names**, it **needs no app, no account and no staff effort to answer "is mine ready?"**.

### 3.3 Value Proposition Canvas

| User side | Product side |
|---|---|
| **Jobs:** Order food, know when it is ready, pay and collect it correctly. For the crew: make orders in the right order and keep the menu accurate | **Features:** Order form with quantities and special requests, order number, live status and position page, staff queue, sold-out toggles |
| **Pains:** Not knowing whether the order was recorded, missing the call, crowding the counter, lost or mixed-up slips, finding out an item ran out too late | **Pain relievers:** Order number and status on the customer's own phone, oldest-first staff list, a "ready" message, sold-out items shown crossed out |
| **Gains:** Walk around instead of waiting, trust that the order is correct, an easier rush for the crew | **Gain creators:** Wait estimate, running total before ordering, one-tap status changes, a count of how much of each item is still to cook |

### 3.4 Existing applications

*Replace or confirm these with your own application analysis. I have not tested these products, so check pricing and features yourself.*

| Existing app | What it does well | Where it falls short | How your app differs |
|---|---|---|---|
| Paper slips and shouting (current practice) | Costs nothing and needs no training | Slips are lost, orders are made out of turn, and customers cannot see their status | Gives every order a number and a visible status |
| Queue and waitlist apps for businesses (for example Qminder, Waitwhile, Qless) | Polished, built for walk-in lines and appointments | Aimed at shops and clinics. Likely more than a small stall needs, and free plans are limited. [TO FILL: confirm from your own analysis] | Built around a food order (items, special requests, sold-out items) and free to run |
| Google Forms with a sheet, or a spreadsheet | Familiar and free | No live status for the customer, and the crew must edit rows by hand | Status and position update by themselves on the customer's phone |

### 3.5 Technology choice

**Options considered:** a responsive web app (Flask and Bootstrap), a native mobile app, a ready-made queue service, and an SMS-based system.

**Weighted decision matrix** (scores 1–5, higher is better). The scores are my own judgement, so adjust them if you disagree.

| Option | Solves the problem ×3 | Team skills ×2 | Cost ×2 | Privacy ×2 | Time to MVP ×1 | Total /50 |
|---|---|---|---|---|---|---|
| Responsive web app (Flask, Bootstrap) | 5 | 5 | 5 | 4 | 5 | **48** |
| Native mobile app | 3 | 2 | 3 | 4 | 1 | 28 |
| Ready-made queue service | 4 | 5 | 2 | 3 | 5 | 37 |
| SMS-based system | 3 | 3 | 2 | 2 | 3 | 26 |

**Chosen technology and rationale:** a responsive web app. A QR code opens it instantly with nothing to install, which suits walk-up customers on weak signal. Flask and Bootstrap are what I already use in the course, hosting can be free, and it stores only a first name and the order. No emerging technology is needed. A native app would force an install, and a ready-made service would not teach the course skills or fit an order-based flow.

---

## 4. Preliminary Requirements

### 4.1 Functional requirements (user stories)

These IDs match `docs/week3/personas.md`.

| ID | User story | Priority (MoSCoW) |
|---|---|---|
| FR-01 | As a customer, I want to see the menu with prices and which items are sold out so that I order only what is available. | Must |
| FR-02 | As a customer, I want to place an order with my name and special requests and get an order number so that the crew can find my order. | Must |
| FR-03 | As a customer, I want to see my order's status on my own phone so that I do not have to ask anyone. | Must |
| FR-04 | As a customer, I want to see how many people are ahead of me and a rough wait so that I can decide how far to walk away. | Must |
| FR-05 | As a customer, I want an unmistakable "ready" message so that I do not miss my order. | Should |
| FR-06 | As a customer, I want to see my items and total so that I can check them before I pay. | Should |
| FR-07 | As a staff member, I want to see active orders oldest first so that I always make the next order in the right turn. | Must |
| FR-08 | As a staff member, I want to see each order's special requests so that I make it correctly. | Should |
| FR-09 | As a staff member, I want to move an order to its next status in one tap so that I can keep cooking. | Must |
| FR-10 | As a staff member, I want to mark an item sold out so that customers cannot order it. | Should |
| FR-11 | As a staff member, I want to cancel or reopen an order so that I can fix mistakes. | Could |
| FR-12 | As a customer, I want to leave the line before my order is started so that I am not charged for something I no longer want. | Should |
| FR-13 | As a customer, I want text-message alerts so that I am told when my order is ready. | Won't (this time) |

### 4.2 Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | A status change made by staff appears on the customer's page within 10 seconds, without a reload |
| NFR-02 | Usability | A first-time customer can place an order unaided in under 60 seconds, and every tap target is at least 44 px high. Every screen scores 90 or higher in Lighthouse accessibility, and nothing scrolls sideways at 375 px wide |
| NFR-03 | Security / privacy | The app collects only a first name and the order, with no email or phone number. All form input is validated on the server. Staff actions use POST only, and staff pages are protected by login before real use |
| NFR-04 | Compatibility | Works in current Chrome on Android phones at 375 px wide and on a laptop, with no install and no account |

### 4.3 MoSCoW summary

- **Must have:** menu, place order, order number, status page, position and wait, oldest-first staff list, one-tap status change (FR-01 to FR-04, FR-07, FR-09)
- **Should have:** ready banner, items and total, special requests on the staff view, sold-out toggle, leave the line (FR-05, FR-06, FR-08, FR-10, FR-12)
- **Could have:** staff cancel or reopen, sound or vibration on "ready", an end-of-night summary (FR-11)
- **Won't have (this time):** online payments, customer accounts, more than one stall, delivery, text-message alerts (FR-13)

---

## 5. Minimum Viable Product (MVP)

### 5.1 MVP features

1. A customer places an order from a menu and gets an order number (FR-01, FR-02).
2. The customer's page shows status, people ahead and a wait estimate, and updates by itself (FR-03, FR-04).
3. The staff page lists active orders oldest first and moves each one forward in one tap (FR-07, FR-09).

Status: these are built in the working Flask app, along with several Should features (ready banner, totals, special requests, sold-out toggle, leave the line). Data is kept in memory for now.

### 5.2 Out of scope

- Online payments: customers pay at the counter, which avoids payment rules and fees.
- Customer accounts and email or phone numbers: these would add privacy duties and are not needed for a one-evening order.
- More than one stall and delivery: the MVP serves a single stall.
- Text-message alerts: they cost money per message and need phone numbers.

### 5.3 Constraints and assumptions

- **Constraints:** one semester, one developer, free hosting, no staff login yet, and in-memory data until the database in Week 4.
- **Assumptions:** customers have a smartphone and some mobile signal, the stall displays a QR code, and the crew has one phone or laptop at the stall.

### 5.4 Feasibility check (TELOS)

| Dimension | Key question | Your assessment |
|---|---|---|
| Technical | Can I build it with my skills and tools? | Yes. Flask, Jinja2, Bootstrap and a little JavaScript, which are course tools. The core loop already runs |
| Economic | Do the benefits justify the costs? | Yes. It needs no hardware and can use a free hosting tier |
| Legal | Does it comply with law and policy (e.g., RA 10173)? | Mostly. It collects only a first name and the order, but staff pages must be protected by login and data should not be kept longer than needed before real use |
| Operational | Will people use it, and can it be run? | Unknown until tested. A real usability test with a customer and a crew member is still to do. The risk is the crew finding it too slow in a real rush |
| Schedule | Can I deliver the MVP this semester? | Yes. The Must features are working, and the remaining work is the database, an API and login |

**Verdict:** Feasible if the usability test shows the crew can use it during a rush and staff login is added before it is used for real.

---

## Submission Checklist

- [x] File saved as `activities/proposed-application/README.md` in my CCC181 repository
- [ ] All `[bracketed placeholders]` replaced and guidance blockquotes removed (name, section, username, date, the research in 1.2 and the application analysis in 3.4 are still to fill)
- [ ] Sections 1–5 complete (1.2 needs real research first)
- [x] Images (if any) placed in `images/` and displaying correctly on GitHub (no images used)
