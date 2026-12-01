# SkewerQ personas (Week 3)

Setting: Mika's skewer stall at a weekend night market. Two people use SkewerQ: the **person waiting** (orders and tracks on their phone) and the **staff member** (works the grill and the counter). Every later design and testing step refers back to these two.

---

## Paolo, the person waiting

> "I don't mind waiting. I just hate not knowing if they forgot me." (interview)

| | |
| --- | --- |
| **Photo or sketch** | Simple icon sketch: a hooded student holding a phone in one hand and a paper cup in the other, standing in a crowd under string lights. (Drawn icon, not a photo of a real person.) |
| **Age, role and background** | 21, 3rd-year IT student. Comes to the night market with two classmates after his last class on Friday. Eats at the stall about twice a month. (interview) |
| **Goals** | 1. Order quickly without elbowing to the counter. 2. Know when his food will be ready so he can walk around and shop meanwhile. 3. Pay the right amount and get the right order, with his "extra spicy" request remembered. |
| **Frustrations** | 1. Staff shout names over the music, and he once missed his call and his skewers went cold. (interview) 2. People keep crowding the counter asking "Is mine ready?" because nobody can see the order. (observation) 3. He cannot tell whether an order was written down at all, because slips are on a clothespin line he can't read. (observation) |
| **Devices and context** | Mid-range Android phone, held in one hand while the other holds a drink. Loud, crowded, bright string lights causing screen glare. Limited prepaid mobile data, and the market's signal is weak. (observation) |
| **Tech comfort** | **High.** Uses food and ride apps daily, but does not want to install anything or make an account for a ₱25 skewer. |
| **Accessibility needs** | One hand busy, so tap targets must be large. Noisy place, so a sound alone is not enough. Glare, so high contrast text. Slow data, so pages must be light and not need images or fonts from the internet. |

### Scenario

Paolo arrives at the market at 7:30 pm with two friends and sees about 25 people packed around Mika's stall. He opens the SkewerQ page on his phone, taps 3 pork skewers and an iced tea, types "Paolo" and "extra spicy" and taps **Place order**. The screen shows a huge **#18** and says two orders are ahead, about 12 minutes. He puts the phone in his pocket and goes to look at the bag stalls with his friends. Ten minutes later he glances at the page, which has refreshed itself to **preparing**. A few minutes after that the screen turns green with "Ready! Come to the counter and show this page." He walks back, shows the number, pays ₱110 and leaves without ever shouting his name.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| Pick items and quantities from the menu, and see what is sold out | Order (`/`) | FR-01 |
| Place an order with name and special request, and get a ticket number | Order (`/`) | FR-02 |
| Check the current status of my order without asking staff | My ticket (`/queue/<id>`) | FR-03 |
| See how many orders are ahead and the estimated wait | My ticket (`/queue/<id>`) | FR-04 |
| Notice clearly that my order is ready | My ticket (`/queue/<id>`) | FR-05 |
| See what I ordered and the total before I pay | My ticket (`/queue/<id>`) | FR-06 |

### What this means for my interface

1. Because Paolo has one hand busy and the market is crowded, my interface must use large tap targets and a single short order form (name plus quantities) on one screen.
2. Because he once missed his name being called and people crowd the counter asking "Is mine ready?", my interface must show his ticket number and status in very large type, and update by itself without him pressing reload.
3. Because he walks away from the stall, my interface must make the **ready** state impossible to miss with a full-width color change and a short instruction, and not rely on sound alone because of the noise. (Sound or vibration is a planned later addition.)
4. Because of glare and weak data, my interface must use high-contrast colors and no external images or web fonts, so the page loads fast and stays readable.

---

## Lyn, the staff member

> "When ten people order at once, the slips get mixed up and I'm guessing who came first." (interview)

| | |
| --- | --- |
| **Photo or sketch** | Simple icon sketch: a person in an apron and cap at a charcoal grill, phone propped against a condiment rack, tongs in one hand. (Drawn icon, not a photo of a real person.) |
| **Age, role and background** | 34, cook and cashier at Mika's stall for six years, working with one other crew member. Left school after senior high and learned everything on the job. (interview) |
| **Goals** | 1. Always know which order to make next, oldest first. 2. Update an order's progress in one tap without stopping the grill. 3. Stop taking orders for items that have run out. |
| **Frustrations** | 1. Paper slips get greasy, blow around or fall behind the grill, so orders are lost or made out of turn. (observation) 2. She finds out the squid ran out only after a customer has already paid for it. (interview) 3. Customers repeatedly ask "Is mine ready yet?" while she is mid-flip, which slows her down. (observation) |
| **Devices and context** | An older Android phone leaning on a rack beside the grill, glanced at between flips. Smoke, heat, string lights overhead, loud music. Hands are often wet or greasy. (observation) |
| **Tech comfort** | **Medium.** Comfortable with messaging apps and mobile wallets, but not with menus, settings or typing long text during a rush. |
| **Accessibility needs** | Greasy or wet hands, so large buttons spaced apart to avoid mis-taps. Glanceable text readable from arm's length in glare. Almost no time per action, so no confirmation dialogs or typing. Phone screen may be partly dirty or scratched. |

### Scenario

At 8:15 pm the rush hits and Lyn has 9 active orders. She glances at the phone on the rack and the Kitchen page shows them oldest first, with **#14 Ana, 2 × pork skewer, "no sauce"** at the top. She makes it, wipes her thumb on her apron and taps the big **Mark preparing** button, then **Mark ready** a few minutes later. A customer leans in and asks "Is mine ready?" and she points at the phone instead of shouting, because the customer's own screen already says preparing. The grill runs out of squid, so she taps **Mark sold out** next to it, and the next customer's menu shows it crossed out. By the end of the night no slip has been lost.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| See all active orders, oldest first, with items | Kitchen (`/staff`) | FR-07 |
| Read each order's special requests | Kitchen (`/staff`) | FR-08 |
| Move an order to its next status in one tap | Kitchen (`/staff`) | FR-09 |
| Mark a menu item sold out or available again | Kitchen (`/staff`) | FR-10 |
| Fix a mistake: cancel or reopen an order (planned) | Kitchen (`/staff`) | FR-11 |

### What this means for my interface

1. Because Lyn's slips get mixed up and she guesses who came first, my interface must list orders oldest first and show the ticket number, name and items together on each card.
2. Because her hands are greasy and she has seconds per action, my interface must use one large button per order that moves it to the next status, with no confirmation dialogs and no typing.
3. Because special requests like "no sauce" decide whether an order is right, my interface must show the note in a distinct, high-contrast color directly inside the order card.
4. Because she learns an item has run out only after a customer paid, my interface must put a sold-out toggle on the same Kitchen page, so one tap hides the item from customers.
5. Because the kitchen is smoky and bright, my interface must refresh by itself and keep text large enough to read at arm's length.
