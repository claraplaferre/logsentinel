-- LogSentinel PostgreSQL Permissions
-- Version: 1.0
-- Principle of Least Privilege

BEGIN;

-- Remove table privileges from PUBLIC
REVOKE ALL PRIVILEGES
ON TABLE
    public.runs,
    public.events,
    public.alerts,
    public.alert_users
FROM PUBLIC;

-- Reset application table privileges
REVOKE ALL PRIVILEGES
ON TABLE
    public.runs,
    public.events,
    public.alerts,
    public.alert_users
FROM logsentinel_app;

-- Grant only required application privileges
GRANT SELECT, INSERT
ON TABLE
    public.runs,
    public.events,
    public.alerts,
    public.alert_users
TO logsentinel_app;

COMMIT;
