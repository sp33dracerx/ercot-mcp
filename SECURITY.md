# Security

This server makes read-only requests to ERCOT. It does not dispatch equipment or
execute trades. Its HTTP transport binds to localhost and has no application
login. Remote hosting requires a separate authenticated HTTPS deployment.

Keep ERCOT credentials in the server environment or your MCP client's secret
configuration. ID tokens expire and must currently be renewed manually.
Never share tokens in issues, logs, screenshots or chat.

For a suspected vulnerability, use GitHub private vulnerability reporting if
available in the published repository. Otherwise privately contact the repository
owner through a verified contact on their profile. A public repository and private
reporting channel have not yet been configured in this source release. Do not
publish credentials or exploit details in a public issue.
