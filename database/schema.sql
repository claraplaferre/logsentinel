-- LogSentinel PostgreSQL Database Schema
-- Version: 1.0

BEGIN;

-- ==================================================
-- Table: runs
-- Stores LogSentinel execution metadata
-- ==================================================

CREATE TABLE runs (
    run_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    executed_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    status TEXT NOT NULL,

    duration_seconds DOUBLE PRECISION NOT NULL,

    CONSTRAINT runs_valid_status
        CHECK (status IN ('success', 'failed')),

    CONSTRAINT runs_valid_duration
        CHECK (
            duration_seconds >= 0
            AND duration_seconds < 'Infinity'::DOUBLE PRECISION
        )
);

-- ==================================================
-- Table: events
-- Stores parsed security events
-- ==================================================

CREATE TABLE events (
    event_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    run_id BIGINT NOT NULL,

    timestamp TIMESTAMP WITHOUT TIME ZONE NOT NULL,

    username TEXT NOT NULL,

    source_ip INET NOT NULL,

    success BOOLEAN NOT NULL,

    CONSTRAINT events_run_fk
        FOREIGN KEY (run_id)
        REFERENCES runs (run_id)
        ON DELETE CASCADE,

    CONSTRAINT events_valid_username
        CHECK (btrim(username) <> ''),

    CONSTRAINT events_valid_source_ip
        CHECK (
            (family(source_ip) = 4 AND masklen(source_ip) = 32)
            OR
            (family(source_ip) = 6 AND masklen(source_ip) = 128)
        )
);

-- ==================================================
-- Table: alerts
-- Stores generated security alerts
-- ==================================================

CREATE TABLE alerts (
    alert_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    run_id BIGINT NOT NULL,

    rule_id TEXT NOT NULL,

    source_ip INET NOT NULL,

    failed_attempts INTEGER NOT NULL,

    CONSTRAINT alerts_run_fk
        FOREIGN KEY (run_id)
        REFERENCES runs (run_id)
        ON DELETE CASCADE,

    CONSTRAINT alerts_valid_rule_id
        CHECK (btrim(rule_id) <> ''),

    CONSTRAINT alerts_valid_failed_attempts
        CHECK (failed_attempts > 0),

    CONSTRAINT alerts_valid_source_ip
        CHECK (
            (family(source_ip) = 4 AND masklen(source_ip) = 32)
            OR
            (family(source_ip) = 6 AND masklen(source_ip) = 128)
        ),

    CONSTRAINT alerts_unique_rule_per_ip
        UNIQUE (run_id, rule_id, source_ip)
);

-- ==================================================
-- Table: alert_users
-- Stores users targeted by security alerts
-- ==================================================

CREATE TABLE alert_users (
    alert_id BIGINT NOT NULL,

    username TEXT NOT NULL,

    CONSTRAINT alert_users_pk
        PRIMARY KEY (alert_id, username),

    CONSTRAINT alert_users_alert_fk
        FOREIGN KEY (alert_id)
        REFERENCES alerts (alert_id)
        ON DELETE CASCADE,

    CONSTRAINT alert_users_valid_username
        CHECK (btrim(username) <> '')
);

-- ==================================================
-- Database indexes
-- Optimize historical queries and security investigations
-- ==================================================

CREATE INDEX idx_runs_executed_at
    ON runs (executed_at);

CREATE INDEX idx_events_run_id
    ON events (run_id);

CREATE INDEX idx_events_timestamp
    ON events (timestamp);

CREATE INDEX idx_events_source_ip
    ON events (source_ip);

CREATE INDEX idx_events_username
    ON events (username);

CREATE INDEX idx_alerts_source_ip
    ON alerts (source_ip);

CREATE INDEX idx_alerts_rule_id
    ON alerts (rule_id);

CREATE INDEX idx_alert_users_username
    ON alert_users (username);

COMMIT;
