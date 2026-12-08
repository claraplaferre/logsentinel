BEGIN;

REVOKE ALL PRIVILEGES ON TABLE
    public.runs,
    public.events,
    public.alerts,
    public.alert_users
FROM logsentinel_api;

GRANT SELECT ON TABLE
    public.runs,
    public.events,
    public.alerts,
    public.alert_users
TO logsentinel_api;

COMMIT;
