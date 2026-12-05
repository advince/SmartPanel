# Security and licensing

Version 1.0 uses HTTP Basic authentication without logout or TLS. Keep the web server on loopback with SSH forwarding or a trusted isolated LAN; never expose it directly to the internet. Protect OAuth tokens, MQTT credentials, calendar cache and backups. Use broker ACLs and TLS where configured. Apache-2.0 applies to SmartPanel, not third-party services or dependencies. Commercial distribution requires separate legal, security and hardware compliance assessment. Session authentication is planned for 1.1, not implemented.
