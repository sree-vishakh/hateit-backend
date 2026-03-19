-- =============================================================================
--  HATEIT  —  Oracle PL/SQL Schema
--  Run as the HATEIT schema owner (or DBA with privileges)
--  Compatible: Oracle 12c R2 / 19c / 21c / XE 21c
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 1. USERS
-- ---------------------------------------------------------------------------
CREATE TABLE HI_USERS (
    id                   NUMBER          GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email                VARCHAR2(254)   NOT NULL,
    username             VARCHAR2(50)    NOT NULL,
    display_name         VARCHAR2(100)   DEFAULT '',
    avatar               VARCHAR2(200),
    phone                VARCHAR2(15)    DEFAULT '',
    password             VARCHAR2(128)   NOT NULL,
    is_active            NUMBER(1)       DEFAULT 1  NOT NULL,
    is_staff             NUMBER(1)       DEFAULT 0  NOT NULL,
    is_superuser         NUMBER(1)       DEFAULT 0  NOT NULL,
    date_joined          TIMESTAMP       DEFAULT SYSTIMESTAMP NOT NULL,
    last_login           TIMESTAMP,
    total_charity_given  NUMBER(12,2)    DEFAULT 0  NOT NULL,
    CONSTRAINT uq_users_email    UNIQUE (email),
    CONSTRAINT uq_users_username UNIQUE (username)
);

CREATE INDEX idx_users_email    ON HI_USERS(email);
CREATE INDEX idx_users_username ON HI_USERS(username);


-- ---------------------------------------------------------------------------
-- 2. AUTH TABLES  (Django JWT token blacklist)
-- ---------------------------------------------------------------------------
CREATE TABLE HI_TOKEN_BLACKLIST_OUTSTANDING (
    id           NUMBER          GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id      NUMBER          NOT NULL REFERENCES HI_USERS(id) ON DELETE CASCADE,
    jti          VARCHAR2(255)   NOT NULL UNIQUE,
    token        CLOB            NOT NULL,
    created_at   TIMESTAMP,
    expires_at   TIMESTAMP       NOT NULL
);

CREATE TABLE HI_TOKEN_BLACKLIST_BLACKLISTED (
    id              NUMBER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    token_id        NUMBER     NOT NULL UNIQUE REFERENCES HI_TOKEN_BLACKLIST_OUTSTANDING(id),
    blacklisted_at  TIMESTAMP  DEFAULT SYSTIMESTAMP NOT NULL
);


-- ---------------------------------------------------------------------------
-- 3. CATEGORIES
-- ---------------------------------------------------------------------------
CREATE TABLE HI_CATEGORIES (
    id     NUMBER        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    slug   VARCHAR2(20)  NOT NULL UNIQUE,
    label  VARCHAR2(50)  NOT NULL
);

INSERT INTO HI_CATEGORIES (slug, label) VALUES ('common',     'Common');
INSERT INTO HI_CATEGORIES (slug, label) VALUES ('people',     'People');
INSERT INTO HI_CATEGORIES (slug, label) VALUES ('countries',  'Countries');
INSERT INTO HI_CATEGORIES (slug, label) VALUES ('religion',   'Religion');
INSERT INTO HI_CATEGORIES (slug, label) VALUES ('characters', 'Characters');
INSERT INTO HI_CATEGORIES (slug, label) VALUES ('movies',     'Movies');
INSERT INTO HI_CATEGORIES (slug, label) VALUES ('books',      'Books');
COMMIT;


-- ---------------------------------------------------------------------------
-- 4. VOTABLE ITEMS
-- ---------------------------------------------------------------------------
CREATE TABLE HI_VOTABLE_ITEMS (
    id           NUMBER          GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id  NUMBER          NOT NULL REFERENCES HI_CATEGORIES(id),
    name         VARCHAR2(200)   NOT NULL,
    description  VARCHAR2(1000)  DEFAULT '',
    image        VARCHAR2(200),
    created_by   NUMBER          REFERENCES HI_USERS(id) ON DELETE SET NULL,
    created_at   TIMESTAMP       DEFAULT SYSTIMESTAMP NOT NULL,
    is_active    NUMBER(1)       DEFAULT 1 NOT NULL,
    hate_count   NUMBER          DEFAULT 0 NOT NULL,
    love_count   NUMBER          DEFAULT 0 NOT NULL,
    CONSTRAINT uq_item_cat_name UNIQUE (category_id, name),
    CONSTRAINT chk_hate_count   CHECK (hate_count >= 0),
    CONSTRAINT chk_love_count   CHECK (love_count >= 0)
);

CREATE INDEX idx_item_category_hate ON HI_VOTABLE_ITEMS (category_id, hate_count DESC);
CREATE INDEX idx_item_hate_global   ON HI_VOTABLE_ITEMS (hate_count DESC);
CREATE INDEX idx_item_love_global   ON HI_VOTABLE_ITEMS (love_count DESC);
CREATE INDEX idx_item_active        ON HI_VOTABLE_ITEMS (is_active);


-- ---------------------------------------------------------------------------
-- 5. VOTES  (aggregate per user × item × vote_type)
-- ---------------------------------------------------------------------------
CREATE TABLE HI_VOTES (
    id           NUMBER         GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id      NUMBER         NOT NULL REFERENCES HI_USERS(id) ON DELETE CASCADE,
    item_id      NUMBER         NOT NULL REFERENCES HI_VOTABLE_ITEMS(id) ON DELETE CASCADE,
    vote_type    VARCHAR2(4)    NOT NULL,
    vote_count   NUMBER         DEFAULT 1 NOT NULL,
    amount_paid  NUMBER(10,2)   NOT NULL,
    charity_cut  NUMBER(10,2)   NOT NULL,
    created_at   TIMESTAMP      DEFAULT SYSTIMESTAMP NOT NULL,
    updated_at   TIMESTAMP      DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT uq_vote_user_item_type UNIQUE (user_id, item_id, vote_type),
    CONSTRAINT chk_vote_type         CHECK (vote_type IN ('hate','love')),
    CONSTRAINT chk_vote_count        CHECK (vote_count > 0)
);

CREATE INDEX idx_vote_user   ON HI_VOTES (user_id);
CREATE INDEX idx_vote_item   ON HI_VOTES (item_id);

-- Auto-update updated_at
CREATE OR REPLACE TRIGGER trg_votes_updated_at
    BEFORE UPDATE ON HI_VOTES
    FOR EACH ROW
BEGIN
    :NEW.updated_at := SYSTIMESTAMP;
END;
/


-- ---------------------------------------------------------------------------
-- 6. VOTE LOGS  (immutable audit trail)
-- ---------------------------------------------------------------------------
CREATE TABLE HI_VOTE_LOGS (
    id           NUMBER        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vote_id      NUMBER        NOT NULL REFERENCES HI_VOTES(id) ON DELETE CASCADE,
    delta        NUMBER        NOT NULL,
    amount_paid  NUMBER(10,2)  NOT NULL,
    charity_cut  NUMBER(10,2)  NOT NULL,
    created_at   TIMESTAMP     DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT chk_vlog_delta CHECK (delta > 0)
);

CREATE INDEX idx_vlog_vote ON HI_VOTE_LOGS (vote_id);


-- ---------------------------------------------------------------------------
-- 7. WALLETS
-- ---------------------------------------------------------------------------
CREATE TABLE HI_WALLETS (
    id               NUMBER       GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id          NUMBER       NOT NULL UNIQUE REFERENCES HI_USERS(id) ON DELETE CASCADE,
    balance          NUMBER(12,2) DEFAULT 0  NOT NULL,
    total_deposited  NUMBER(12,2) DEFAULT 0  NOT NULL,
    total_spent      NUMBER(12,2) DEFAULT 0  NOT NULL,
    charity_given    NUMBER(12,2) DEFAULT 0  NOT NULL,
    created_at       TIMESTAMP    DEFAULT SYSTIMESTAMP NOT NULL,
    updated_at       TIMESTAMP    DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT chk_wallet_balance CHECK (balance >= 0)
);

CREATE OR REPLACE TRIGGER trg_wallets_updated_at
    BEFORE UPDATE ON HI_WALLETS
    FOR EACH ROW
BEGIN
    :NEW.updated_at := SYSTIMESTAMP;
END;
/


-- ---------------------------------------------------------------------------
-- 8. WALLET TRANSACTIONS  (ledger)
-- ---------------------------------------------------------------------------
CREATE TABLE HI_WALLET_TXN (
    id           NUMBER         GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    wallet_id    NUMBER         NOT NULL REFERENCES HI_WALLETS(id) ON DELETE CASCADE,
    txn_type     VARCHAR2(10)   NOT NULL,
    amount       NUMBER(12,2)   NOT NULL,
    description  VARCHAR2(500)  DEFAULT '',
    reference    VARCHAR2(200)  DEFAULT '',
    created_at   TIMESTAMP      DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT chk_txn_type CHECK (txn_type IN ('deposit','vote','refund'))
);

CREATE INDEX idx_wtxn_wallet ON HI_WALLET_TXN (wallet_id);
CREATE INDEX idx_wtxn_date   ON HI_WALLET_TXN (created_at DESC);


-- ---------------------------------------------------------------------------
-- 9. PAYMENT ORDERS  (Razorpay)
-- ---------------------------------------------------------------------------
CREATE TABLE HI_PAYMENT_ORDERS (
    id                    NUMBER        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id               NUMBER        NOT NULL REFERENCES HI_USERS(id) ON DELETE CASCADE,
    razorpay_order_id     VARCHAR2(100) NOT NULL UNIQUE,
    razorpay_payment_id   VARCHAR2(100) DEFAULT '',
    razorpay_signature    VARCHAR2(300) DEFAULT '',
    amount                NUMBER(10,2)  NOT NULL,
    method                VARCHAR2(4)   DEFAULT 'upi' NOT NULL,
    status                VARCHAR2(10)  DEFAULT 'created' NOT NULL,
    created_at            TIMESTAMP     DEFAULT SYSTIMESTAMP NOT NULL,
    updated_at            TIMESTAMP     DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT chk_pay_method CHECK (method IN ('upi','card')),
    CONSTRAINT chk_pay_status CHECK (status IN ('created','paid','failed','refunded'))
);

CREATE INDEX idx_payord_user   ON HI_PAYMENT_ORDERS (user_id);
CREATE INDEX idx_payord_status ON HI_PAYMENT_ORDERS (status);

CREATE OR REPLACE TRIGGER trg_payord_updated_at
    BEFORE UPDATE ON HI_PAYMENT_ORDERS
    FOR EACH ROW
BEGIN
    :NEW.updated_at := SYSTIMESTAMP;
END;
/


-- ---------------------------------------------------------------------------
-- 10. CHARITY SUMMARY VIEW  (convenience read)
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW HI_V_CHARITY_SUMMARY AS
SELECT
    SUM(charity_given)  AS total_charity_given,
    COUNT(*)            AS total_wallets
FROM HI_WALLETS;


-- ---------------------------------------------------------------------------
-- 11. LEADERBOARD VIEW — Top 100 Most Hated
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW HI_V_TOP100_HATED AS
SELECT
    vi.id,
    c.label   AS category,
    vi.name,
    vi.hate_count,
    vi.love_count,
    vi.hate_count + vi.love_count AS total_votes,
    ROUND(vi.hate_count * 100.0 / NULLIF(vi.hate_count + vi.love_count, 0), 1) AS hate_pct
FROM HI_VOTABLE_ITEMS vi
JOIN HI_CATEGORIES c ON c.id = vi.category_id
WHERE vi.is_active = 1
ORDER BY vi.hate_count DESC
FETCH FIRST 100 ROWS ONLY;


-- ---------------------------------------------------------------------------
-- 12. LEADERBOARD VIEW — Top 100 Most Loved
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW HI_V_TOP100_LOVED AS
SELECT
    vi.id,
    c.label   AS category,
    vi.name,
    vi.hate_count,
    vi.love_count,
    vi.hate_count + vi.love_count AS total_votes,
    ROUND(vi.love_count * 100.0 / NULLIF(vi.hate_count + vi.love_count, 0), 1) AS love_pct
FROM HI_VOTABLE_ITEMS vi
JOIN HI_CATEGORIES c ON c.id = vi.category_id
WHERE vi.is_active = 1
ORDER BY vi.love_count DESC
FETCH FIRST 100 ROWS ONLY;

COMMIT;
