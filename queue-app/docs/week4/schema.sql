CREATE TABLE menu_items (
    id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name         varchar(60)  NOT NULL UNIQUE,
    price        numeric(8,2) NOT NULL CHECK (price >= 0),
    is_available boolean      NOT NULL DEFAULT true
);

CREATE TABLE market_nights (
    id         integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    night_date date NOT NULL UNIQUE
);

CREATE TABLE orders (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    night_id      integer     NOT NULL REFERENCES market_nights(id) ON DELETE RESTRICT,
    order_no      integer     NOT NULL CHECK (order_no > 0),
    customer_name varchar(30) NOT NULL CHECK (length(btrim(customer_name)) > 0),
    note          varchar(80),
    status        varchar(20) NOT NULL DEFAULT 'received'
                  CHECK (status IN ('received', 'preparing', 'ready', 'picked up', 'cancelled', 'no-show')),
    submit_token  uuid        NOT NULL UNIQUE,
    created_at    timestamptz NOT NULL DEFAULT now(),
    UNIQUE (night_id, order_no)
);

CREATE TABLE order_items (
    order_id     integer      NOT NULL REFERENCES orders(id)     ON DELETE CASCADE,
    menu_item_id integer      NOT NULL REFERENCES menu_items(id) ON DELETE RESTRICT,
    quantity     integer      NOT NULL CHECK (quantity BETWEEN 1 AND 20),
    unit_price   numeric(8,2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (order_id, menu_item_id)
);

CREATE TABLE staff_users (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username      varchar(30)  NOT NULL UNIQUE CHECK (length(username) >= 3),
    password_hash varchar(255) NOT NULL,
    created_at    timestamptz  NOT NULL DEFAULT now()
);

-- Helpful index for the staff queue and for "people ahead"
CREATE INDEX orders_queue_idx ON orders (night_id, status, created_at);
