# Director Pattern website

Intended public URL: https://director.metal-sole.com/
Agent entrypoint: https://director.metal-sole.com/install.md

This is the public introduction, outside the installable `pattern/` payload.
The pattern is the starter under `pattern/starter`. Its block, cards, manuals and
install/update guides in the public GitHub package are canonical. The website
summarizes them and links there; it is not an installer. The page and the agent
guide link only files that exist in this repository, and `tests/site.test.mjs`
checks their copy against the starter's own files. The page shows no revision
number: its badge links the starter README, which states the current
`starter_revision`, and `/version.json` serves that number for the update
check.
Visitors paste requests into their existing project agent, rather than a terminal.
The browser cannot inspect a local project or claim an installation is present.
Install and update requests use `https://director.metal-sole.com` as the public
front door. A visible **For an agent** link opens `install.md`; that guide directs
authorized work straight to the canonical GitHub package and exact reviewed SHA.
It must not ask an agent to return to the website and repeat the same request.

## Build and background preview

Requires Node.js 22+. The existing Wrangler CLI handles Worker preview/publishing.
No runtime packages, backend, accounts, analytics, external fonts, or trackers.

```sh
cd site
npm test
npm run build
npm run dev
```

The build copies exactly ten allowlisted files from `public/` into disposable
`dist/` (dynamic Worker routes such as `/version.json` are handled in
`src/worker.mjs`, not copied into `dist/`). It never traverses the source
repository, `.director/`, or `.reference/`. Keep private receipts, screenshots,
browser fixtures, and raw source evidence out of this directory. `dist/`, logs,
and local Wrangler cache are ignored. Stop only the preview/browser processes
started for this site's checks.

## Publication and rollback

Preparation is local until a publication receipt confirms a deployment.
Source pushes do not publish. When publication is authorized, use the existing
Wrangler login and `npm run deploy` to deploy Worker `director-pattern-site`.
The configuration has no routes: attach only `director.metal-sole.com` as this
Worker's custom domain as a separate scoped action. Leave sibling domains,
other Workers and zone-wide policies intact. No credential belongs in source.

Before publication: run tests/build, inspect the exact `dist/` list, then use
headless desktop (1440), phone (390), and small-phone (320) checks for overflow,
navigation, all three copy buttons, denied-clipboard selection, reduced motion,
and keyboard operation. Keep QA artifacts outside the repository. Compare
the page with current contracts, especially setup/status and update claims.

After publication: verify normal DNS/TLS, HTML and explicit Markdown root
responses, HEAD, `install.md`, `llms.txt`, `version.json` (`GET`/`HEAD` JSON
fields and cache headers, plus `405` on disallowed methods), asset bytes, and
missing/private-path 404s. Check ordinary agent clients as well as a browser. Do
not assume a shared edge policy is necessary; diagnose any specific failure before
changing a hostname-scoped rule. Record the actual deployment/version and verified
URL.

Record `wrangler deployments list --name director-pattern-site`. Roll back to a
known-good version with `wrangler rollback VERSION_ID --name director-pattern-site`
or deploy its reviewed source revision. A first launch has no prior site version;
record that limit. Domain removal is separate from a code rollback.

## Agent discovery

The page visibly links `install.md`, with HTML and HTTP alternate links.
`llms.txt` indexes the guide and canonical package. Root clients explicitly
preferring `text/markdown` receive the guide; browsers and wildcard clients
receive HTML. Both vary on Accept. These conventions help discovery, without
promising automatic installation or version detection.

## Version metadata endpoint

`GET` and `HEAD` `/version.json` are served dynamically by `src/worker.mjs`
(routed before static assets via `run_worker_first` in `wrangler.jsonc`, not
placed in `dist/`). Other methods return `405` with `Allow: GET, HEAD` and
`Cache-Control: no-store`.

On an edge cache miss, the Worker performs two bounded (`<= 65536` bytes,
4-second timeout) non-API reads with `User-Agent: Director-Pattern-site-version`:

- `https://github.com/bladnman/director_pattern/info/refs?service=git-upload-pack`:
  Git smart-HTTP pkt-line advertisement, resolving exact `refs/heads/main` to a
  lowercase 40-hex `source_sha`.
- `https://raw.githubusercontent.com/bladnman/director_pattern/<source_sha>/pattern/starter/manifest.json`:
  SHA-pinned starter manifest, validating `format: "director-flat-starter"`,
  numeric `starter_version`, and safe `starter_revision`.

A `200` response returns JSON (`schema_version: 1`, `source`, `source_sha`,
`starter_version`, `starter_revision`) with
`Content-Type: application/json; charset=utf-8`,
`Cache-Control: public, max-age=60, s-maxage=60`, and
`X-Content-Type-Options: nosniff`, and populates `caches.default` under the
canonical `GET /version.json` key via `ctx.waitUntil`. `HEAD` returns status and
headers with an empty body. Upstream fetch, timeout, size, pkt-line, or manifest
validation failures return `502` JSON
`{"error":"Upstream version metadata unavailable"}` with
`Cache-Control: no-store` and `X-Content-Type-Options: nosniff`, and are never
cached.

## Presentation and boundaries

A warm neutral page with a restrained rust accent introduces the Director, its
workers and the request store with a diagram and one labeled illustrative request.
Installation, checking setup, and manual updates each have a copyable request.
The page says what the installer writes (the Director block and the project-owned
settings section in AGENTS.md, and the payload under `.director/`), what it needs,
and the seven names it refuses, taken from `pattern/starter/install.py`; any other
tracker is left to the agent to stop on and integrate by review.
The status example explains the four sparse markers and the **📋 SitRep** report
heading without claiming activity. That heading belongs to a labeled status report,
given when several streams moved or the user asks and not on a clock, while the
checked Project Director keeps its `🎬` reply prefix; workers and scoped child
Directors use assigned emoji names. The update section summarizes update discovery
(on the Project Director's first reply of a session, after a break and whenever the
user asks, with a new revision mentioned once per conversation; notify by default,
“always update director pattern” for project-scoped standing authorization, or off),
the backup and comparison of installed, current and incoming versions, what is
managed and what stays project-owned, and that fresh host trials are the
maintainers' work and not part of a project's update. No checking model, scheduler
or dependency installation is described or added.

The agent guide separates a fresh install, an update of an installed starter made
from the project's own conversation, and reviewed integration for a project with
its own startup instructions or tracker. It tells the layouts apart by the startup
route, never by a directory: a project with the Director block is a starter
installation whatever sits under `.director/engine/tools/`, and it tells a project
on the engine layout (no Director block; its startup hook reads
`.director/PATTERN.md`) to stop, because a starter revision is not an update for
it, and points to the migration notes' entry for that case. It gives the installer
commands and their limits and sends update work to the pinned revision's update
guide and migration notes. An installer need not already be a Director. Beside its
first claim, in the hero, the page says that these are the rules the pattern gives
an agent and that how an agent follows them is a separate thing to check. The site
makes no adoption, performance, customer, or behavioral guarantees.

## Local verification

`npm test` runs 18 tests: ten page, guide and Worker contract tests in
`tests/site.test.mjs` and eight `/version.json` cases in `tests/version.test.mjs`
(offline, with mocked upstream and cache). The contract tests read the starter's
block, cards, project-section template, manifest, guides and installer, so copy
that drifts from the pattern fails here. They also resolve every repository link on
the page, in the guide and in `llms.txt` to a file in this checkout, and run the
ten-file build.

December 4, 2026: the page, the agent guide and `llms.txt` were rewritten for the
starter as it stood in this checkout (revision 3.16). All 18 tests and the ten-file
build passed. No rendered-browser check ran on this copy, so the pre-publication
checks under Publication and rollback are still due: the copy changed inside the
existing structure and styles, and text lengths changed in the hero diagram, the
start note and the marker example. The status example still reports on change
with no clock, as in the December 3, 2026 copy. No live Wrangler preview, live
GitHub read or deployment ran. These local results do not establish deployment,
adoption or agent behavior, and these source changes do not update the live
website.
