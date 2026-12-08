# SkewerQ: Project Proposal

## Title details

| | |
| --- | --- |
| **App** | SkewerQ, an order tracker |
| **Setting** | Mika's skewer stall at a weekend night market |
| **Name** | [FULL NAME] |
| **Student ID** | [STUDENT ID] |
| **Section** | [SECTION] |
| **Date** | [DATE] |

## 1. Problem

Mika runs a small food stall at a weekend night market, with a crew of two. During the dinner rush more than 30 people crowd the counter at once. Orders are written on paper slips and names are shouted over the music.

The result is that slips get lost or made out of order, customers keep asking "is mine ready?", some walk away and miss their food, and Mika only finds out an item has run out after a customer has paid for it.

## 2. Who will use it

| User | What they need |
| --- | --- |
| **Customers (the people waiting)** | An order number, a status they can check on their own phone (received, preparing, ready), a rough wait, and a clear "ready" message. No account and no app to install. |
| **Stall crew (cook and cashier)** | The oldest order first, special requests visible, one tap to move an order forward, and a quick way to mark an item sold out. It must work with wet hands in a loud, bright place. |
| **Owner (Mika)** | Accurate orders with no lost slips, and control of the menu. Later: a summary of how the night went. |

## 3. Proposed solution

SkewerQ is a small web app. A customer scans a QR code at the stall, picks items and gets an order number. Their phone shows the order's status and how many people are ahead, and updates by itself. The crew uses a kitchen page that lists orders oldest first and moves them forward with one tap.

## 4. Features

**Must have (the core loop)**
1. Place an order: items, quantities, name and a special request.
2. An automatic order number, in order of arrival.
3. Status flow: received, preparing, ready, picked up.
4. A customer page with the number, status and position, reached by QR code.
5. A staff page listing the active orders.

**Should have**
- A sold-out toggle on the menu.
- An estimated wait.
- A clear "ready" message on the customer page.
- Cancel an order.
- Server-side checks on every form.

**Nice to have**
- A summary of the night (orders, busiest hour, popular items).
- Text message alerts.
- A big "now serving" screen at the stall.
- Staff login.

**Out of scope for now:** online payments, customer accounts, more than one stall, and delivery.

## 5. Technology

| Part | Choice | Why |
| --- | --- | --- |
| Back end | Python and Flask | Taught in the course, and small enough to finish |
| Pages | Jinja2 templates | Part of Flask |
| Look and feel | Bootstrap 5 and my own colours | Responsive layout and an accessible navbar with little code |
| Live updates | JavaScript fetching a small JSON route | No extra servers to run |
| Data | In memory for the first version | Simple, and replaced by a database in Week 4 |
| Version control | Git and GitHub, with feature branches and pull requests | Course workflow |

## 6. Plan

| When | Goal |
| --- | --- |
| Week 2 | Flask starter app renamed to SkewerQ, a menu (`SERVICES`) and tickets with a `status` |
| Week 3 | Personas, wireframes, the Bootstrap layout, the order form, the order page, the staff page, an accessibility check and a usability test |
| Week 4 | Move orders and the menu into a database |
| Week 6 | Turn the status route into a proper REST API |
| Later | Staff login, and a secret key kept in an environment variable (Week 11) |

## 7. Risks

| Risk | What I will do |
| --- | --- |
| The staff page is too slow or fiddly during a real rush | Use large buttons, keep one main action per row, and test with a real person |
| Weak signal at the market | Keep pages light, and show when the status is out of date |
| Orders are lost when the server restarts | Accept this for the first version, and move to a database in Week 4 |
| Too many features | Build the core loop first, and keep the rest on the "nice to have" list |
| Staff pages are open to anyone for now | Say so clearly, and add login in a later week |

## 8. How I will know it works

- A customer can place an order and see their number, status and position without asking anyone.
- Staff can move an order from received to picked up in a few taps.
- Every screen scores 90 or higher in Lighthouse accessibility and works at 375 px wide.
- At least one real person from the setting can finish the three main tasks.

## 9. Sources and tools

I plan to use **Claude (Anthropic)** to help draft documents and code, and I will check the results myself. Other sources: the Flask and Bootstrap 5.3 documentation, and the course materials.
