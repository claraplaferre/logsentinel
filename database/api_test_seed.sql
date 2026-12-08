BEGIN;

DO $$
DECLARE
    test_run_id BIGINT;
    test_alert_id BIGINT;
BEGIN
    IF current_database() <> 'logsentinel_test' THEN
        RAISE EXCEPTION 'Test seed requires logsentinel_test';
    END IF;

    INSERT INTO runs (status, duration_seconds)
    VALUES ('success', 0.125)
    RETURNING run_id INTO test_run_id;

    INSERT INTO events
        (run_id, timestamp, username, source_ip, success)
    VALUES
        (test_run_id, '2026-01-01 10:00:00',
         'api_test_admin', '203.0.113.42', FALSE),

        (test_run_id, '2026-01-01 10:00:01',
         'api_test_root', '203.0.113.42', FALSE),

        (test_run_id, '2026-01-01 10:00:02',
         'api_test_guest', '203.0.113.42', FALSE),

        (test_run_id, '2026-01-01 10:00:03',
         'api_test_ipv6', '2001:db8::1', TRUE);

    INSERT INTO alerts
        (run_id, rule_id, source_ip, failed_attempts)
    VALUES
        (test_run_id, 'LS-001', '203.0.113.42', 3)
    RETURNING alert_id INTO test_alert_id;

    INSERT INTO alert_users (alert_id, username)
    VALUES
        (test_alert_id, 'api_test_admin'),
        (test_alert_id, 'api_test_root'),
        (test_alert_id, 'api_test_guest');
END $$;

COMMIT;
