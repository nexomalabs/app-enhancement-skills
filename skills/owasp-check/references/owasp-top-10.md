# OWASP Top 10:2025, what to look for

The official text is at https://top10.owasp.org/2025/. The points below are a practical selection, not a copy of it. Choose what fits the app, and read the code around each hit.

## A01 Broken Access Control
Go through the full list of routes, one by one. This is where reading pays most.
- Does the **server** check the right to do this, or does the page only hide the button?
- Records found by an id from the request: is the owner checked as well? Try another user's id, in reading, changing **and** deleting.
- Admin routes, exports, file downloads, background jobs, GraphQL fields, websockets: the same check as the normal pages?
- Can a user send fields that are not theirs to set, such as `role`, `price`, `userId`, `isPaid`?
- Hosted databases (Supabase, Firebase and others): are the row or document rules on, for each table and bucket? "Signed in" alone is not enough.
- Changes by cookie login without protection against requests from other sites (CSRF). CORS that reflects any origin and also allows credentials.
- The server opens an address that the user gives (SSRF): can it reach `localhost`, inner addresses or the cloud's metadata address, also after a redirect?
- Paths built from input (`../`). Redirects to any address.

## A02 Security Misconfiguration
- Debug mode, test routes, sample accounts, default passwords, open admin or documentation pages in the live settings.
- Storage, database or cache that anybody on the internet can reach.
- Missing headers: `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options`, protection against framing.
- Cookies without `HttpOnly`, `Secure` and `SameSite`.
- Secrets inside what is sent to the browser: variables starting with `NEXT_PUBLIC_`, `VITE_`, `EXPO_PUBLIC_` or `REACT_APP_` are public. Some keys are meant to be; check which kind it is.
- XML readers that load outside entities. Containers that run as root. Cloud roles that may do everything.

## A03 Software Supply Chain Failures
- Known holes: `npm audit`, `pnpm audit`, `yarn npm audit`, `pip-audit`, `bundle audit`, `cargo audit`, `govulncheck ./...`, `composer audit`, `dotnet list package --vulnerable --include-transitive`. Use what is installed.
- Is there a lock file, is it committed, and does the build use it (`npm ci`, not `npm install`)?
- Packages without care for years, with a name that looks like a famous one, or from an unusual address. Install scripts.
- CI: actions from others fixed to a full commit id, tokens with few rights, no secrets for code from strangers' pull requests (`pull_request_target`), no input placed straight into a shell line.
- Scripts from other servers loaded into the page. Base images without a fixed version.

## A04 Cryptographic Failures
- Passwords: Argon2id, scrypt, bcrypt or PBKDF2 with a high count. Never MD5, SHA-1 or a plain SHA-256.
- Keys and passwords in the code or its history: `scripts/find_secrets.py`.
- `Math.random()` or similar for tokens, codes or passwords. Use the system's secure generator.
- Connections without TLS, or with the certificate check switched off (`rejectUnauthorized: false`, `verify=False`).
- Old or home-made encryption: DES, RC4, ECB, a fixed IV, encryption without an integrity check.
- Personal data kept or sent though nobody needs it, or stored in caches and addresses.

## A05 Injection
Follow input to each place where it is read as a language.
- **Database**: SQL built by joining text, `raw` or `unsafe` calls of the ORM, column names and sort order from input, objects in place of text in MongoDB queries.
- **Page (XSS)**: `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, `|safe`, `html_safe`, Markdown turned into HTML, `javascript:` links, uploaded SVG files.
- **System**: `exec`, `system`, `shell=True`, also options that begin with `-`.
- **Code and templates**: `eval`, `new Function`, templates built from input.
- **Others**: LDAP, XPath, mail headers, log lines.
- **AI models**: text from outside inside a prompt is a risk of its own kind, with its own list: see [llm-top-10.md](llm-top-10.md).

The cure is to keep data and command apart (parameters, safe output by the framework). Filtering of bad words is not enough.

## A06 Insecure Design
Read the rules of the business, not only the code.
- Limits for what costs money or can be abused: sign-up, codes by SMS, invitations, uploads, AI calls.
- Is the price, the discount or the number worked out on the server? Negative numbers, a voucher used twice, two requests at the same moment.
- Can steps be left out, such as the payment before the delivery?
- In an app for several companies: what keeps their data apart, and is it in one place or repeated by hand?
- Uploads: type, size, name, and where they are served from.
- Do dangerous actions ask again, such as a change of the e-mail address?

## A07 Authentication Failures
- Limits for wrong passwords and codes, per account and per address.
- Does the answer tell whether an account exists, at login, sign-up and reset?
- Reset links and codes: random, short-lived, usable once, and tied to the account.
- A new session id after login. Signing out and a new password end the old sessions on the server.
- JWT: signature really verified and not only decoded, algorithm fixed, expiry, issuer and audience checked, a strong key.
- OAuth: `state` and PKCE, exact redirect addresses, and no joining of accounts by an unverified e-mail address.
- Weak or known passwords allowed? Is a second factor offered, at least for admins?

## A08 Software or Data Integrity Failures
- Unsafe reading of objects from outside: `pickle`, `yaml.load` without the safe loader, PHP `unserialize`, Java `ObjectInputStream`, .NET `BinaryFormatter`.
- Webhooks, above all from payment services: is the signature checked on the raw body, and is a repeat harmless?
- Cookies or hidden fields with data that the server believes without a signature.
- Updates and plugins that are loaded without checking a signature. Outside scripts without `integrity`.
- JavaScript that merges input deeply into objects (`__proto__`).

## A09 Security Logging and Alerting Failures
- Are logins, failed logins, refused access, changed rights and payments written down, with who and when?
- Do logs contain passwords, tokens, card numbers or whole requests?
- Does anybody get a message when something unusual happens? Often only the user knows: ask, or list it under "Not checked".
- Can input with line breaks forge a log line? Can the attacked app delete its own logs?

## A10 Mishandling of Exceptional Conditions
- **Failing open**: if the permission check, the signature check or the limit throws an error, does the request go on? Look at each `catch` near these checks.
- Empty `catch` blocks, ignored return values, promises without handling.
- Error pages with stack traces, queries, paths or versions.
- Something that stops half-way: is the money taken but nothing delivered? Is there a transaction?
- Missing, empty, very large or wrongly typed values. Files, connections and locks that stay open after an error. Calls without a time limit.
