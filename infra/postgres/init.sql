-- Fintech reconciliation schema with observability tables

CREATE TABLE customers (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE invoices (
    id              SERIAL PRIMARY KEY,
    invoice_number  TEXT NOT NULL UNIQUE,
    customer_id     INT NOT NULL REFERENCES customers(id),
    amount_cents    BIGINT NOT NULL,
    currency        TEXT NOT NULL DEFAULT 'USD',
    status          TEXT NOT NULL DEFAULT 'open',
    due_date        DATE NOT NULL,
    issued_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE payments (
    id              SERIAL PRIMARY KEY,
    payment_ref     TEXT NOT NULL UNIQUE,
    customer_id     INT NOT NULL REFERENCES customers(id),
    amount_cents    BIGINT NOT NULL,
    currency        TEXT NOT NULL DEFAULT 'USD',
    status          TEXT NOT NULL DEFAULT 'settled',
    settled_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ledger_entries (
    id              SERIAL PRIMARY KEY,
    invoice_id      INT REFERENCES invoices(id),
    payment_id      INT REFERENCES payments(id),
    entry_type      TEXT NOT NULL,
    amount_cents    BIGINT NOT NULL,
    description     TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE reconciliation_runs (
    id              SERIAL PRIMARY KEY,
    invoice_number  TEXT NOT NULL,
    matched         BOOLEAN NOT NULL,
    variance_cents  BIGINT NOT NULL DEFAULT 0,
    resolution      TEXT,
    agent_trace     JSONB NOT NULL DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE policy_documents (
    id          SERIAL PRIMARY KEY,
    title       TEXT NOT NULL,
    category    TEXT NOT NULL,
    content     TEXT NOT NULL,
    embedding   REAL[] DEFAULT NULL
);

-- Seed data
INSERT INTO customers (name, email) VALUES
    ('Acme Corp', 'billing@acme.example'),
    ('Globex LLC', 'ap@globex.example'),
    ('Initech', 'finance@initech.example');

INSERT INTO invoices (invoice_number, customer_id, amount_cents, status, due_date) VALUES
    ('INV-1001', 1, 125000, 'open', CURRENT_DATE + INTERVAL '14 days'),
    ('INV-1002', 2, 89000, 'paid', CURRENT_DATE - INTERVAL '3 days'),
    ('INV-1003', 3, 45000, 'open', CURRENT_DATE + INTERVAL '7 days');

INSERT INTO payments (payment_ref, customer_id, amount_cents, status) VALUES
    ('PAY-9001', 1, 124500, 'settled'),
    ('PAY-9002', 2, 89000, 'settled'),
    ('PAY-9003', 3, 45000, 'pending');

INSERT INTO ledger_entries (invoice_id, payment_id, entry_type, amount_cents, description) VALUES
    (1, 1, 'payment_applied', 124500, 'Partial match – $5.00 variance'),
    (2, 2, 'payment_applied', 89000, 'Full settlement'),
    (3, NULL, 'invoice_issued', 45000, 'Awaiting payment');

INSERT INTO policy_documents (title, category, content) VALUES
    ('Amount tolerance', 'reconciliation',
     'Accept payment variances up to $10.00 or 0.5% of invoice amount without escalation.'),
    ('Escalation threshold', 'reconciliation',
     'Variances above $500 require manual review by the finance operations team.'),
    ('Payment aging', 'invoicing',
     'Invoices overdue by more than 30 days should trigger a collections workflow.');
