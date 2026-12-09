# SkewerQ REST API (v1)

Base URL: `http://127.0.0.1:5000/api/v1`

## Conventions

- **JSON everywhere:** All request bodies (for `POST` and `PATCH`) and all responses use `Content-Type: application/json`.
- **Timestamps:** Dates and times are ISO-8601 strings with timezone offset (for example, `2026-12-09T04:15:02+00:00`).
- **Standard error format:** Every `4xx` and `5xx` error under `/api/v1` returns the same JSON envelope (`errors` is included on `422` validation failures):

```json
{
  "title": "Invalid order.",
  "status": 422,
  "errors": {
    "customer_name": "Required, up to 80 characters."
  }
}
```

## Endpoints Overview

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/v1/services` | List active menu items available to order |
| `GET` | `/api/v1/tickets` | List orders filtered by status and paginated |
| `GET` | `/api/v1/tickets/<id>` | Get a single order with line items and queue position |
| `POST` | `/api/v1/tickets` | Place a new order into tonight's queue |
| `PATCH` | `/api/v1/tickets/<id>` | Transition an order to its next allowed status |
| `DELETE` | `/api/v1/tickets/<id>` | Permanently delete an order |
| `POST` | `/api/v1/services/<id>/call-next` | Start preparing the oldest `received` order containing a menu item |
| `GET` | `/api/v1/menu-items` | List all menu items (active and inactive) |
| `GET` | `/api/v1/menu-items/<id>` | Get a single menu item |
| `POST` | `/api/v1/menu-items` | Create a new menu item |
| `PATCH` | `/api/v1/menu-items/<id>` | Update a menu item's name, price, availability, or active flag |

---

### GET /api/v1/services

Returns all active menu items (`is_active = true`) ordered by ID.

- **Parameters:** None

**200 OK**
```json
[
  {
    "id": 1,
    "name": "Pork BBQ",
    "price": 35.0,
    "is_available": true,
    "is_active": true
  },
  {
    "id": 2,
    "name": "Chicken Isaw",
    "price": 20.0,
    "is_available": true,
    "is_active": true
  }
]
```

**405 Method Not Allowed** (e.g., `DELETE /api/v1/services`)
```json
{
  "status": 405,
  "title": "Method Not Allowed"
}
```

---

### GET /api/v1/tickets

Returns a paginated list of orders ordered oldest-first (`created_at, id`).

- **Query parameters:**
  - `status` (optional, default `"received"`): One of `received`, `preparing`, `ready`, `picked up`, `cancelled`, `no-show`.
  - `service_id` (optional integer): Filter to orders containing this `menu_item_id`.
  - `limit` (optional integer, default `20`, min `1`, max `100`): Page size.
  - `offset` (optional integer, default `0`, min `0`): Number of records to skip.

**200 OK** (`GET /api/v1/tickets?status=received&limit=20&offset=0`)
```json
{
  "items": [
    {
      "id": 1,
      "order_no": 1,
      "customer_name": "Paolo",
      "note": "Extra spicy",
      "status": "received",
      "items": [
        {
          "menu_item_id": 1,
          "name": "Pork BBQ",
          "quantity": 2,
          "unit_price": 35.0
        }
      ],
      "total": 70.0,
      "position": 1,
      "in_line": 1,
      "created_at": "2026-12-09T04:15:02+00:00",
      "called_at": null
    }
  ],
  "total": 1,
  "limit": 20,
  "offset": 0
}
```

**400 Bad Request** (`GET /api/v1/tickets?status=nope`)
```json
{
  "status": 400,
  "title": "Unknown status 'nope'."
}
```

---

### GET /api/v1/tickets/\<id\>

Returns a single order by ID, including its current `position` and `in_line` count (`null` once finished).

- **Path parameters:**
  - `id` (integer): Order ID.

**200 OK** (`GET /api/v1/tickets/1`)
```json
{
  "id": 1,
  "order_no": 1,
  "customer_name": "Paolo",
  "note": "Extra spicy",
  "status": "received",
  "items": [
    {
      "menu_item_id": 1,
      "name": "Pork BBQ",
      "quantity": 2,
      "unit_price": 35.0
    }
  ],
  "total": 70.0,
  "position": 1,
  "in_line": 1,
  "created_at": "2026-12-09T04:15:02+00:00",
  "called_at": null
}
```

**404 Not Found** (`GET /api/v1/tickets/99999`)
```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### POST /api/v1/tickets

Creates a new order for tonight's market night with status `"received"`.

- **Body:**
  - `customer_name` (string, required, 1–80 chars)
  - `note` (string, optional, up to 200 chars)
  - `items` (non-empty array of `{ "menu_item_id": int, "quantity": int }`, `quantity` 1–50)

```json
{
  "customer_name": "Paolo",
  "note": "Extra spicy",
  "items": [
    { "menu_item_id": 1, "quantity": 2 }
  ]
}
```

**201 Created** · `Location: /api/v1/tickets/1`
```json
{
  "id": 1,
  "order_no": 1,
  "customer_name": "Paolo",
  "note": "Extra spicy",
  "status": "received",
  "items": [
    {
      "menu_item_id": 1,
      "name": "Pork BBQ",
      "quantity": 2,
      "unit_price": 35.0
    }
  ],
  "total": 70.0,
  "position": 1,
  "in_line": 1,
  "created_at": "2026-12-09T04:15:02+00:00",
  "called_at": null
}
```

**422 Unprocessable Entity**
```json
{
  "title": "Invalid order.",
  "status": 422,
  "errors": {
    "customer_name": "Required, up to 80 characters.",
    "items[0].menu_item_id": "No such menu item.",
    "items[0].quantity": "Must be an integer between 1 and 50."
  }
}
```

---

### PATCH /api/v1/tickets/\<id\>

Updates an order's status using the allowed state transitions:
- `received` → `preparing` or `cancelled`
- `preparing` → `ready`, `cancelled`, or `received`
- `ready` → `picked up`, `no-show`, or `preparing`

- **Path parameters:**
  - `id` (integer): Order ID.
- **Body:**
```json
{
  "status": "preparing"
}
```

**200 OK**
```json
{
  "id": 1,
  "order_no": 1,
  "customer_name": "Paolo",
  "note": "Extra spicy",
  "status": "preparing",
  "items": [
    {
      "menu_item_id": 1,
      "name": "Pork BBQ",
      "quantity": 2,
      "unit_price": 35.0
    }
  ],
  "total": 70.0,
  "position": 1,
  "in_line": 1,
  "created_at": "2026-12-09T04:15:02+00:00",
  "called_at": "2026-12-09T04:16:10+00:00"
}
```

**409 Conflict** (e.g., jumping directly from `preparing` to `picked up` without marking `ready` first)
```json
{
  "status": 409,
  "title": "Cannot go from 'preparing' to 'picked up'."
}
```

---

### DELETE /api/v1/tickets/\<id\>

Permanently deletes an order and its line items.

- **Path parameters:**
  - `id` (integer): Order ID.

**204 No Content**
*(Empty response body)*

**404 Not Found** (`DELETE /api/v1/tickets/1` after it was already deleted)
```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### POST /api/v1/services/\<id\>/call-next

Locks and claims (`FOR UPDATE SKIP LOCKED`) the oldest `received` order containing menu item `<id>`, setting its status to `"preparing"` and recording `called_at`.

- **Path parameters:**
  - `id` (integer): Menu item (`service_id`) ID.
- **Body:** None

**200 OK** (`POST /api/v1/services/1/call-next`)
```json
{
  "id": 1,
  "order_no": 1,
  "customer_name": "Paolo",
  "note": "Extra spicy",
  "status": "preparing",
  "items": [
    {
      "menu_item_id": 1,
      "name": "Pork BBQ",
      "quantity": 2,
      "unit_price": 35.0
    }
  ],
  "total": 70.0,
  "position": 1,
  "in_line": 1,
  "created_at": "2026-12-09T04:15:02+00:00",
  "called_at": "2026-12-09T04:16:10+00:00"
}
```

**409 Conflict** (no `received` orders contain that menu item)
```json
{
  "status": 409,
  "title": "No orders are waiting for this menu item."
}
```

---

### GET /api/v1/menu-items

Returns all menu items (both active and inactive) ordered by ID.

- **Parameters:** None

**200 OK**
```json
[
  {
    "id": 1,
    "name": "Pork BBQ",
    "price": 35.0,
    "is_available": true,
    "is_active": true
  }
]
```

**405 Method Not Allowed** (`DELETE /api/v1/menu-items`)
```json
{
  "status": 405,
  "title": "Method Not Allowed"
}
```

---

### GET /api/v1/menu-items/\<id\>

Returns a single menu item by ID.

- **Path parameters:**
  - `id` (integer): Menu item ID.

**200 OK** (`GET /api/v1/menu-items/1`)
```json
{
  "id": 1,
  "name": "Pork BBQ",
  "price": 35.0,
  "is_available": true,
  "is_active": true
}
```

**404 Not Found** (`GET /api/v1/menu-items/99999`)
```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### POST /api/v1/menu-items

Adds a new menu item.

- **Body:**
  - `name` (string, required, unique, 1–80 chars)
  - `price` (number, required, `0.01` to `9999.99`)
  - `is_available` (boolean, optional, default `true`)
  - `is_active` (boolean, optional, default `true`)

```json
{
  "name": "Betamax",
  "price": 25.0
}
```

**201 Created** · `Location: /api/v1/menu-items/5`
```json
{
  "id": 5,
  "name": "Betamax",
  "price": 25.0,
  "is_available": true,
  "is_active": true
}
```

**422 Unprocessable Entity**
```json
{
  "title": "Invalid menu item.",
  "status": 422,
  "errors": {
    "price": "Must be between 0.01 and 9999.99."
  }
}
```

---

### PATCH /api/v1/menu-items/\<id\>

Partially updates an existing menu item (such as toggling `is_available` when an item sells out).

- **Path parameters:**
  - `id` (integer): Menu item ID.
- **Body** (at least one field required: `name`, `price`, `is_available`, `is_active`):
```json
{
  "is_available": false
}
```

**200 OK**
```json
{
  "id": 5,
  "name": "Betamax",
  "price": 25.0,
  "is_available": false,
  "is_active": true
}
```

**422 Unprocessable Entity**
```json
{
  "title": "Invalid menu item update.",
  "status": 422,
  "errors": {
    "is_available": "Must be true or false."
  }
}
```