# Valet Key and Claim Check

The cloud patterns lesson moved large data out of the request path: a **valet key** lets a
client talk to storage directly with a narrow, expiring permission, and a **claim check** sends a
reference instead of the payload. This kata builds both: HMAC-signed URLs that are checked for
tampering, expiry, permission and size, and a content-addressed claim check that stores each
payload once and notices corruption. Press **Enter** to create the kata folder and open it.
