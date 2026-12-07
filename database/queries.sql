-- LogSentinel Security Investigation Queries
-- Version: 1.0

-- 1. Execution summary
SELECT
    r.run_id,
    COUNT(e.event_id) AS total_events,
    COUNT(*) FILTER (WHERE NOT e.success) AS failed,
    COUNT(*) FILTER (WHERE e.success) AS successful,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE NOT e.success)
        / NULLIF(COUNT(e.event_id), 0), 2
    ) AS failure_rate
FROM runs r
LEFT JOIN events e ON r.run_id = e.run_id
GROUP BY r.run_id
ORDER BY r.run_id;


-- 2. Top suspicious IP addresses
SELECT
    run_id,
    host(source_ip) AS ip_address,
    COUNT(*) AS failed_attempts,
    COUNT(DISTINCT username) AS targeted_users
FROM events
WHERE NOT success
GROUP BY run_id, source_ip
ORDER BY run_id, failed_attempts DESC;


-- 3. Most targeted accounts
SELECT
    run_id,
    username,
    COUNT(*) AS failed_attempts
FROM events
WHERE NOT success
GROUP BY run_id, username
ORDER BY run_id, failed_attempts DESC, username;


-- 4. Alerts by detection rule
SELECT
    run_id,
    rule_id,
    COUNT(*) AS total_alerts,
    SUM(failed_attempts) AS detected_attempts
FROM alerts
GROUP BY run_id, rule_id
ORDER BY run_id, rule_id;


-- 5. Security incident investigation
SELECT
    r.run_id,
    r.executed_at,
    a.rule_id,
    host(a.source_ip) AS ip_address,
    a.failed_attempts,
    ARRAY_AGG(u.username ORDER BY u.username)
        FILTER (WHERE u.username IS NOT NULL)
        AS targeted_users
FROM runs r
JOIN alerts a ON r.run_id = a.run_id
LEFT JOIN alert_users u ON a.alert_id = u.alert_id
GROUP BY
    r.run_id,
    r.executed_at,
    a.alert_id,
    a.rule_id,
    a.source_ip,
    a.failed_attempts
ORDER BY r.run_id, a.rule_id;


-- 6. Query execution plan
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM events
WHERE run_id = 11
AND source_ip = '203.0.113.42';
