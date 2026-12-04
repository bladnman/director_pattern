# Director Pattern website

Intended public URL: https://director.metal-sole.com/
Agent entrypoint: https://director.metal-sole.com/install.md

This is the public introduction, outside the installable `pattern/` payload.
The canonical contracts and install/update protocols remain in the public GitHub
package. The website summarizes them and links there; it is not an installer.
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

A warm neutral page with a restrained rust accent introduces the Director, a
Request Manager (one per complete outcome, directing specialists), and the shared
recorder with a diagram and one labeled illustrative request.
Installation, checking setup, and manual updates each have a copyable request.
Tracked/lean options and existing tracker preservation stay visible. The status
example explains the four sparse markers and the **📋 SitRep** report heading
without claiming activity. That heading belongs to a labeled status report, given
when several streams moved or the user asks and not on a clock, while
the checked project Director retains its `🎬` response prefix; managers and other
actors use assigned identities. The page names the adoption prerequisites (role
index, durable capability/authority policy, Recorder routing policy, identity
roster locator). PROJECT holds enduring context; runtime controls are resolved at
use, and observations stay in assignment/receipt/activity evidence outside startup.
Updates preserve project policy and historical evidence without carrying old host
mappings forward as configuration. The agent guide explains the small
common bootstrap and one canonical index, standalone role definitions, whole-chain
startup audit for first install, incremental updates with checks selected from
affected changes, and separate fresh-host verification. Updates pin and review the
current protocol even when installed guidance predates incremental checks, while
preserving project-owned rules and adaptations. Unchanged startup reuses applicable
evidence; structural startup changes or defects require the full audit, and only
affected behaviors require fresh trials. An installer need not already be a Director;
it must not invent a pattern abstract in globally loaded startup files.
The site makes no adoption, performance, customer, or behavioral guarantees.

## Local verification

December 3, 2026, report-on-change copy: the status example on the human page no
longer describes a report about every five minutes. It now matches starter revision
3.15: report when something changes, answer status when asked, and use the labeled
**📋 SitRep** when several streams moved or status is requested; no clock or timer.
The 📋 signal line and this file's presentation note changed with it. `install.md`,
`llms.txt`, styles, script and the Worker are unchanged. The marker test was renamed
and now also asserts the new sentences and the absence of cadence wording on the
page. All 17 local tests and the ten-file build passed. The rest of the human page
still tells the v1.1.0 Request Manager story, whose legacy engine keeps its own
five-minute report. No rendered-browser check or deployment ran.

*December 4, 2026 addition:* the legacy engine dropped its five-minute report on
December 4, 2026 and also reports on change. No site page, Worker, test or
deployment changed with it.

November 30, 2026, `/version.json` Worker endpoint: added `/version.json` routing
in `wrangler.jsonc` (`run_worker_first`) and `src/worker.mjs` (edge-cached
`GET`/`HEAD` JSON resolving GitHub non-API `info/refs` and SHA-pinned
`raw.githubusercontent.com` manifest, `405` on other methods, `no-store` `502` on
upstream/validation failures). Static HTML, `install.md`, `llms.txt`, and the
ten-file `dist/` allowlist remain unchanged. All 17 local unit/contract tests
(offline mocked upstream and cache) and the ten-file build passed; live Wrangler
preview, rendered-browser checks, live GitHub network reads, and deployment did
not run.

November 1, 2026, source-only agent-guide correction: installation/update discovery
now selects the actual package and manifest instead of imposing legacy-v1 staffing
on the flat candidate. The three copied requests remain unchanged; verification
checks only applicable installed requirements. `llms.txt` uses the canonical
selector rather than a missing update path. Runtime role/badge/protocol details
stay in the selected package. The human page and assets are unchanged; these source
edits do not deploy or update the live website.
All nine site contract tests passed, including the ten-file build and actual
canonical guide-link resolution. No rendered-site check or deployment ran.

October 24, 2026, enduring-context copy: all 8 site tests and the ten-file build
passed. The obsolete host-mapping phrase assertion was removed while role/identity
and asset-boundary checks remain. This semantic copy change has no layout or style
changes; rendered QA and fresh-host behavior were not tested. No deployment ran.

October 23, 2026, incremental-update copy: all 8 site tests and the 10-file build
passed using the bundled Node runtime. These are static/Worker/asset checks;
rendered layout and fresh-host update behavior were not re-tested for this copy.

After the Director / Request Manager revision, all eight site contract cases pass.
A quick headless look at 1440, 760, 390 and 320 pixels found no horizontal
overflow and a readable diagram. The copy-button, keyboard, denied-clipboard,
reduced-motion, JavaScript-disabled, Worker and independent-review checks in the
next paragraph describe the earlier director/worker revision and are not re-run
for this one.

Earlier revision, October 17, 2026: seven site contract cases passed. All 30
repository tests passed at the initial launch; the unchanged helper is outside this
website revision. The production build contains ten allowlisted files. Background
headless checks at 1440, 390 and 320 pixels verify all three exact copy requests,
keyboard activation and denied-clipboard selection, visible anchor navigation,
reduced-motion rendering and no horizontal overflow. The page loads without script
errors, failed requests or external asset requests. Installation text and
navigation remain available with JavaScript disabled. Local Worker checks verify
HTML/Markdown negotiation, HEAD, the guide's content type and a private-path 404.
An independent review checked contract accuracy, role-first setup checks, privacy
and publication scope. These local results do not establish deployment, adoption,
or agent behavior.


## Active-project update discovery — October 23, 2026

The page/agent guide summarize the canonical daily discovery contract: notify by
default while active, at most once per rolling 24 hours including failures, and
“always update director pattern” for project-scoped standing authorization. The
checked project Director alone initiates metadata checks. Automatic updates use
the existing safe update protocol; no checking model, scheduler, or dependency
installation is added. These source changes do not update the live website.
