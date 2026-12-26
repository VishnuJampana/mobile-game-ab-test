-- One row per player who installed the game and was randomly assigned to a variant.

DROP TABLE IF EXISTS ab_users;

CREATE TABLE ab_users (
    userid          INTEGER PRIMARY KEY,
    version         TEXT    NOT NULL CHECK (version IN ('gate_30', 'gate_40')),
    sum_gamerounds  INTEGER NOT NULL CHECK (sum_gamerounds >= 0),   -- raw rounds in first 14 days
    rounds_capped   INTEGER NOT NULL,                               -- rounds capped at the pooled 99.9th percentile
    retention_1     INTEGER NOT NULL CHECK (retention_1 IN (0, 1)), -- came back 1 day after install
    retention_7     INTEGER NOT NULL CHECK (retention_7 IN (0, 1))  -- came back 7 days after install
);

CREATE INDEX idx_ab_version ON ab_users (version);
