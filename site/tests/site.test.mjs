import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import worker, { prefersMarkdown } from '../src/worker.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
test('ordinary browsers and wildcard clients retain HTML; only an explicit Markdown preference changes it', () => {
  for (const accept of ['', '*/*', 'text/html', 'text/html,application/xhtml+xml,*/*;q=0.8', 'text/markdown;q=0', 'text/markdown;q=.4,text/html;q=.9', 'text/markdown;q=no']) assert.equal(prefersMarkdown(accept), false, accept);
  for (const accept of ['text/markdown', 'text/markdown,text/html', 'text/markdown;q=.9,text/html;q=.5', 'TEXT/MARKDOWN; Q=1', 'text/markdown,*/*;q=.8']) assert.equal(prefersMarkdown(accept), true, accept);
});

test('root GET/HEAD negotiate the guide, preserve errors and expose cache/discovery headers', async () => {
  for (const method of ['GET', 'HEAD']) for (const markdown of [false, true]) {
    let assetPath;
    const env = { ASSETS: { fetch: async request => {
      assetPath = new URL(request.url).pathname;
      return new Response('fixture', { status: 200, headers: { 'Content-Type': 'text/html', Vary: 'Accept-Encoding' } });
    } } };
    const response = await worker.fetch(new Request('https://director.metal-sole.com/', { method, headers: { Accept: markdown ? 'text/markdown' : '*/*' } }), env);
    assert.equal(assetPath, markdown ? '/install.md' : '/');
    assert.equal(response.status, 200);
    assert.equal(response.headers.get('Vary'), 'Accept-Encoding, Accept');
    assert.match(response.headers.get('Link'), /install\.md.*text\/markdown/);
    assert.equal(response.headers.get('Content-Location'), markdown ? '/install.md' : null);
    assert.equal(await response.text(), method === 'HEAD' ? '' : 'fixture');
    if (markdown) assert.match(response.headers.get('Content-Type'), /^text\/markdown/);
  }
  const response = await worker.fetch(new Request('https://director.metal-sole.com/', { headers: { Accept: 'text/markdown' } }), { ASSETS: { fetch: async () => new Response('missing', { status: 404 }) } });
  assert.equal(response.status, 404);
});

test('non-root paths and other methods pass unchanged to assets', async () => {
  for (const [path, method] of [['/install.md', 'GET'], ['/missing', 'HEAD'], ['/', 'POST']]) {
    const request = new Request(`https://director.metal-sole.com${path}`, { method });
    const response = await worker.fetch(request, { ASSETS: { fetch: async received => {
      assert.equal(received, request);
      return new Response('fixture', { status: 404 });
    } } });
    assert.equal(response.status, 404);
    assert.equal(response.headers.get('Link'), null);
  }
});

test('copyable requests agree between the human page and agent guide', async () => {
  const html = await readFile(new URL('../public/index.html', import.meta.url), 'utf8');
  const guide = await readFile(new URL('../public/install.md', import.meta.url), 'utf8');
  const requests = [...html.matchAll(/<code id="(?:install|verify|update)-request">([^<]+)<\/code>/g)].map(match => match[1]);
  assert.equal(requests.length, 3);
  for (const request of requests) assert.ok(guide.includes(`\n${request}\n`), request);
  assert.equal(requests[0], 'Install the Director Pattern in this project: https://director.metal-sole.com');
  assert.equal(requests[2], 'Update the Director Pattern in this project from https://director.metal-sole.com');
  for (const [, anchor] of html.matchAll(/href="#([^"]+)"/g)) assert.ok(html.includes(`id="${anchor}"`), anchor);
});

const publicText = name => readFile(new URL(`../public/${name}`, import.meta.url), 'utf8');
const repoText = path => readFile(new URL(`../../${path}`, import.meta.url), 'utf8');
const blob = 'https://github.com/bladnman/director_pattern/blob/main/';

test('the public front door exposes an agent guide that proceeds to canonical GitHub installation', async () => {
  const html = await publicText('index.html');
  const guide = await publicText('install.md');
  assert.match(html, /<nav[^>]*>[\s\S]*href="\/install\.md">For an agent<\/a>[\s\S]*<\/nav>/);
  assert.match(guide, /canonical GitHub installation\s+protocol linked above/);
  assert.match(guide, /Do not send the user back to this website to repeat the same\s+request/);
  for (const path of ['pattern/README.md', 'pattern/INSTALL.md', 'pattern/starter/payload/UPDATES.md', 'pattern/starter/MIGRATIONS.md']) assert.ok(guide.includes(blob + path), path);
  assert.match(guide, /exact reviewed commit/);
  assert.match(guide, /Copy only the manifest-selected payload/);
  assert.ok(html.includes(`href="${blob}pattern/starter/payload/UPDATES.md">Read the update guide`));
});

test('the four sparse markers and exact report label agree with the starter block and cards, and the page states no report clock', async () => {
  const html = await publicText('index.html');
  const guide = await publicText('install.md');
  const block = await repoText('pattern/starter/agents/block.md');
  const supervision = await repoText('pattern/starter/payload/cards/supervision.md');
  const badge = await repoText('pattern/starter/payload/cards/badge.md');
  assert.deepEqual([...html.matchAll(/<dt>([^<]+)<\/dt>/g)].map(match => match[1]), ['❓', '🖐️', '🎬', '📋']);
  for (const marker of ['❓', '🖐️', '🎬']) assert.ok(block.includes(marker), marker);
  assert.match(html, /<h4 class="sitrep-heading">📋 SitRep<\/h4>/);
  assert.match(html, /report when something changes, without being asked/);
  assert.match(html, /No clock runs: a quiet stretch needs no report/);
  assert.doesNotMatch(html, /five[ -]minutes?|periodic|interval|overdue|cadence/i);
  for (const document of [html, guide, supervision]) {
    assert.ok(document.includes('📋 SitRep'));
    assert.doesNotMatch(document, /\bSitrep\b/);
  }
  assert.match(guide, /SitRep\*\* follow the installed block and cards/);
  assert.match(block, /tell the user \(a child Director: your parent\) when something changes/);
  assert.match(block, /A quiet stretch needs no report, clock or timer/);
  assert.match(supervision, /Tell them when something changes/);
  assert.match(supervision, /No\s+clock runs: a quiet stretch/);
  assert.match(supervision, /a labeled \*\*📋 SitRep\*\* helps; reserve 📋 for that heading/);
  assert.match(badge, /prefix every user-facing reply with 🎬/);
  assert.match(html, /The checked Project Director keeps its 🎬 reply prefix/);
});

test('the human page and agent guide tell the current starter story, checked against the starter files', async () => {
  const html = await publicText('index.html');
  const guide = await publicText('install.md');
  const llms = await publicText('llms.txt');
  const block = await repoText('pattern/starter/agents/block.md');
  const section = await repoText('pattern/starter/agents/project-section.md');
  const supervision = await repoText('pattern/starter/payload/cards/supervision.md');
  const badge = await repoText('pattern/starter/payload/cards/badge.md');
  const updates = await repoText('pattern/starter/payload/UPDATES.md');
  const starterReadme = await repoText('pattern/starter/README.md');
  const packageReadme = await repoText('pattern/README.md');
  const installer = await repoText('pattern/starter/install.py');
  const manifest = JSON.parse(await repoText('pattern/starter/manifest.json'));

  // The Director routes work to workers and judges returns: page claims and their source lines.
  assert.match(html, /<strong>Workers<\/strong>/);
  assert.match(html, /<strong>Request store<\/strong>/);
  assert.match(html, /routes the detailed work to workers/);
  assert.match(block, /You own the conversation, the intended result and acceptance/);
  assert.match(block, /You route; workers execute/);
  assert.match(block, /Capture each actionable request and later addition exactly before dependent work/);
  assert.match(block, /Judge each return against the whole intended result, not the part that passed/);
  assert.match(block, /Keep the user's request open until each obligation is reconciled with their exact words/);
  assert.match(html, /What a worker returns is a submission to review, not automatic acceptance/);
  // The behaviour disclaimer sits beside the first claim, in the hero, ahead of the later sections.
  assert.match(html, /<p class="hero-detail">[^<]*These are the rules the pattern gives your agent; how an agent on your host follows them is a separate thing to check\.<\/p>/);
  assert.ok(html.indexOf('how an agent on your host follows them') < html.indexOf('id="how-it-works"'));
  assert.match(supervision, /A worker's return is a submission, not acceptance/);

  // The block in AGENTS.md, the project section, the cards and the store.
  const cards = manifest.payload.filter(name => name.startsWith('cards/'));
  assert.equal(cards.length, 8);
  for (const name of manifest.payload) assert.ok((await readFile(new URL(`../../pattern/starter/payload/${name}`, import.meta.url))).length > 0, name);
  for (const document of [html, guide]) {
    assert.match(document, /eight action cards/);
    assert.match(document, /AGENTS\.md/);
    assert.match(document, /Python 3\.10 or later on macOS or Linux \(checked on macOS\)/);
  }
  assert.match(starterReadme, /current executed checks are\s+macOS/);
  assert.match(starterReadme, /Python3\.10\+ on POSIX with stdlib `fcntl` \(macOS\/Linux\)/);
  assert.match(starterReadme, /No package manager, network, service, daemon or scheduler is installed/);
  assert.match(packageReadme, /The installer writes two things into the project's AGENTS\.md/);
  for (const command of ['python3 pattern/starter/install.py plan --target /path/to/project', 'python3 pattern/starter/install.py install --target /path/to/project']) {
    assert.ok(guide.includes(`\n${command}\n`), command);
    assert.ok(packageReadme.includes(`\n${command}\n`), command);
  }
  const guards = installer.match(/^GUARDS = \(([^)]*)\)$/m)[1].split(',').map(value => value.trim().replace(/"/g, ''));
  assert.deepEqual([...guards].sort(), ['.director', '.producer', '.program', '.team', 'AGENTS.md', 'CLAUDE.md', 'requests']);
  // The page and the guide name exactly the names install.py refuses, and send any other tracker to review.
  const pageRefusal = html.match(/The installer refuses and writes nothing if (.*?) In that case, or if the project keeps any other tracker, your agent stops and prepares a reviewed integration/);
  assert.ok(pageRefusal, 'page refusal sentence');
  assert.deepEqual([...pageRefusal[1].matchAll(/<code>([^<]+)<\/code>/g)].map(match => match[1]).sort(), [...guards].sort());
  const guideRefusal = guide.match(/An existing ([^]*?) makes it\s+refuse without writing\./);
  assert.ok(guideRefusal, 'guide refusal sentence');
  assert.deepEqual([...guideRefusal[1].matchAll(/`([^`]+)`/g)].map(match => match[1]).sort(), [...guards].sort());
  assert.match(guide, /It refuses nothing else: for any other tracker, stop\s+and integrate by review/);
  assert.match(guide, /refuses only the names listed in the next section and cannot detect any other\s+tracker/);
  for (const document of [html, guide]) assert.doesNotMatch(document, /its own tracker, the installer refuses|The installer\s+refuses these cases/);
  assert.match(installer, /conflicts = \[name for name in GUARDS/);

  // The guide's cases follow pattern/INSTALL.md: installed starter, engine-layout stop, reviewed integration.
  // Pattern prose is matched with its line wraps flattened, so a rewrap there does not fail these pins.
  const selector = (await repoText('pattern/INSTALL.md')).replace(/\s+/g, ' ');
  const migrationNotes = await repoText('pattern/starter/MIGRATIONS.md');
  const migrations = migrationNotes.replace(/\s+/g, ' ');
  for (const document of [guide, selector]) {
    assert.match(document, /An update is a reviewed\s+operation, never a reinstall/);
    assert.match(document, /no Director block; its startup hook reads\s+`\.director\/PATTERN\.md`/);
    assert.match(document, /`\.director\/engine\/tools\/`/);
    assert.doesNotMatch(document, /`\.director\/engine\/` present/);
    assert.match(document, /"From the engine layout"/);
    assert.doesNotMatch(document, /The installer refuses an existing\s+installation/);
  }
  assert.match(guide, /\*\*Installed starter\*\* \(the Director block in its AGENTS\.md and a starter receipt\s+under `\.director\/`\)/);
  assert.match(selector, /\*\*installed starter\*\* \(the Director block in its AGENTS\.md\s+and a starter receipt under `\.director\/`\)/);
  assert.match(guide, /\*\*Engine layout\*\* \(no Director block; its startup hook reads\s+`\.director\/PATTERN\.md`\): stop\. A new starter revision is not an update for it, so\s+do not copy the starter payload over it or run the installer/);
  assert.match(guide, /Files under\s+`\.director\/engine\/tools\/` do not make a starter installation an engine layout: a\s+project generated from a template keeps its request-store backend there/);
  assert.match(selector, /Files under `\.director\/engine\/tools\/` do not change\s+this: a project generated from a template keeps its request-store backend there/);
  for (const document of [guide, migrations]) assert.match(document, /[Tt]ell the (?:two )?layouts apart by the startup\s+route, never by a directory/);
  assert.match(migrations, /It is not on the engine layout and updates normally under\s+the entries below, whatever sits under `\.director\/engine\/tools\/`/);
  assert.match(guide, /a project with the Director block updates here,\s+whatever sits under `\.director\/engine\/tools\/`/);
  assert.match(selector, /a new starter\s+revision\s+is\s+not\s+an\s+update\.\s+Stop:\s+do\s+not\s+copy\s+the\s+starter\s+payload\s+over\s+it/);
  assert.match(migrationNotes, /^## From the engine layout \(the startup hook reads `\.director\/PATTERN\.md`\)$/m);
  assert.match(migrations, /\*\*Stop\.\*\* Do not lay the starter payload over it, run the starter installer/);
  assert.match(guide, /one with no Director block, whose\s+startup hook reads `\.director\/PATTERN\.md`, is on the engine layout and stops, as\s+the case list above says/);
  assert.match(starterReadme, /The executable installer provisions tracked mode only/);
  assert.doesNotMatch(html, /\blean\b/i);

  // Every installed path the guide names is in the manifest payload or written by the installer.
  const installed = [...guide.matchAll(/`\.director\/([^`]+)`/g)].map(match => match[1]).filter(Boolean);
  assert.ok(installed.includes('UPDATES.md') && installed.includes('cards/update-check.md') && installed.includes('cards/badge.md'));
  for (const name of installed) {
    if (name === 'engine/tools/' || name === 'PATTERN.md') assert.ok(!manifest.payload.some(file => file === 'PATTERN.md' || file.startsWith('engine')), 'the starter manifest installs neither');
    else assert.ok(manifest.payload.includes(name) || name === 'install.json', name);
  }
  assert.ok(guide.includes('`python3 .director/startup_check.py`') && section.includes('`python3 .director/startup_check.py`'));
  assert.match(starterReadme, /writes `\.director\/install\.json`/);

  // Roles and the marker.
  assert.ok(section.includes('`general-worker`') && section.includes('`sub-director` (scoped child Director)'));
  assert.match(html, /a general worker, and a scoped child Director/);
  assert.match(block, /Worker: only if this project's Director, the user or an explicit assignment names you one/);
  assert.match(block, /Otherwise you are the Project Director/);
  assert.match(block, /role names grant nothing/);
  assert.match(html, /The marker is not for workers or scoped child Directors; they use an assigned emoji name/);
  assert.match(badge, /Workers and scoped child Directors run no check[^.]*never show or inherit 🎬/);
  assert.match(html, /<p class="status-limit">[^<]*Project Director role[^<]*It does not certify behavior or tell you whether workers are currently running\.<\/p>/);
  assert.match(badge, /🎬 claims three things and nothing more/);

  // Updates: the check follows session events (first reply, a break, the user's request) with one notice per
  // conversation, as the starter says; the three preferences; and no fresh trials in a project's update.
  const updateCard = await repoText('pattern/starter/payload/cards/update-check.md');
  const agree = [
    ['first reply', /first reply in a session/, /first reply of a\s+session/, /first reply of a\s+session/, /first reply of a\s+session/],
    ['a break', /when a conversation resumes or is compacted/, /after each break \(a compaction or session\s+resume\)/, /after a break: a compaction or resume/, /after a break\s+\(compaction or resume\)/],
    ['on request', /whenever you ask/, /whenever the user asks to check for updates/, /whenever the user asks to check for updates/, /whenever the user asks/],
    ['one notice per conversation', /it tells you once in that conversation/, /once per conversation for a given new revision/, /once per conversation for a given new revision/, /once\s+per conversation/],
  ];
  for (const [event, page, starter, card, agentGuide] of agree) {
    assert.match(html, page, `page: ${event}`);
    assert.match(updates, starter, `UPDATES.md: ${event}`);
    assert.match(updateCard, card, `update-check card: ${event}`);
    assert.match(guide, agentGuide, `agent guide: ${event}`);
  }
  // Neither the site nor the starter text states a once-a-day or 24-hour limit (known-bad: "checks at most once a day"
  // on the page and "at most once per rolling 24 hours" in UPDATES.md).
  const retiredWindow = /once a day|at most once|24[- ]?hours?|\b24h\b|\bdaily\b|\brolling\b|throttl|next_check_at|not_due/i;
  for (const [name, text] of [['index.html', html], ['install.md', guide], ['llms.txt', llms], ['UPDATES.md', updates],
    ['cards/update-check.md', updateCard], ['agents/block.md', block], ['pattern/starter/README.md', starterReadme]]) {
    assert.doesNotMatch(text, retiredWindow, name);
  }
  assert.match('checks at most once a day', retiredWindow);
  assert.match('at most once per rolling 24 hours', retiredWindow);
  for (const phrase of ['update director pattern', 'always update director pattern']) {
    assert.ok(html.includes(`“${phrase}”`), phrase);
    assert.ok(updates.includes(phrase), phrase);
  }
  assert.match(updates, /No source code is fetched or executed/);
  assert.match(updates, /They are not part of a project's update/);
  assert.match(guide, /Fresh host trials are not part of a project's update/);
  assert.doesNotMatch(html, /fresh-agent trials|full startup audit/i);
  assert.match(guide, /Do not rewrite a receipt, pick a receipt by date, or\s+create roles or files to make the check pass/);
  assert.match(llms, /choose between a fresh install, an update and reviewed integration/);
  assert.match(packageReadme, /choose between a fresh install, an update and\s+reviewed integration/);
});

test('no public file links or teaches a retired layout (the guide only tells an engine-layout project to stop), and the page hard-codes no revision number', async () => {
  const manifest = JSON.parse(await repoText('pattern/starter/manifest.json'));
  const starterReadme = await repoText('pattern/starter/README.md');
  for (const name of ['index.html', 'install.md', 'llms.txt', '404.html']) {
    const document = await publicText(name);
    assert.doesNotMatch(document, /Request\s+Manager|Recorder|(?<!package[- ])\bmanagers?\b|specialists?|\bv1\b|v\d+\.\d+\.\d+|README-v1|INSTALL-v1|pattern\/engine|pattern\/manifest\.json|\blegacy\b|flat[- ]starter|source candidate|releases\/tag/i, name);
  }
  for (const name of ['index.html', 'llms.txt', '404.html']) assert.doesNotMatch(await publicText(name), /engine/i, name);
  assert.doesNotMatch((await publicText('install.md')).replace(/`\.director\/engine\/tools\/`|[Ee]ngine layout/g, ''), /engine/i);
  const html = await publicText('index.html');
  const [, badgeLine] = html.match(/<p class="candidate">(.*?)<\/p>/);
  assert.equal(badgeLine, `<a href="${blob}pattern/starter/README.md">Current version on GitHub</a> · Evolving in public`);
  assert.doesNotMatch(badgeLine, /\d/);
  assert.match(String(manifest.starter_revision), /^\d+\.\d+$/);
  assert.ok(starterReadme.includes(`\`starter_revision\` (now ${manifest.starter_revision})`));
});

test('every repository link on the page, the guide and llms.txt resolves to a file in the canonical package', async () => {
  for (const name of ['index.html', 'install.md', 'llms.txt']) {
    const document = await publicText(name);
    const links = [...document.matchAll(/https:\/\/github\.com\/bladnman\/director_pattern[^\s)"<]*/g)].map(match => match[0]);
    assert.ok(links.length > 0, name);
    for (const link of links) {
      if (link === 'https://github.com/bladnman/director_pattern') continue;
      assert.ok(link.startsWith(blob), `${name}: ${link}`);
      const path = link.slice(blob.length).split('#')[0];
      assert.ok((await readFile(new URL(`../../${path}`, import.meta.url))).length > 0, `${name}: ${path}`);
    }
    if (name !== 'index.html') assert.ok(links.includes(blob + 'pattern/INSTALL.md'), name);
  }
  const guide = await publicText('install.md');
  for (const path of ['pattern/README.md', 'pattern/INSTALL.md', 'pattern/starter/README.md', 'pattern/starter/manifest.json', 'pattern/starter/payload/UPDATES.md', 'pattern/starter/MIGRATIONS.md']) assert.ok(guide.includes(blob + path), path);
  assert.ok((await repoText('pattern/starter/install.py')).length > 0);
});

test('production output contains only reviewed public assets, not installation/private state', async () => {
  execFileSync(process.execPath, ['scripts/build.mjs'], { cwd: root });
  const names = (await readdir(new URL('../dist/', import.meta.url))).sort();
  assert.deepEqual(names, ['404.html', '_headers', 'index.html', 'install.md', 'llms.txt', 'mark.svg', 'robots.txt', 'script.js', 'sitemap.xml', 'styles.css']);
  for (const name of names) {
    const value = await readFile(new URL(`../dist/${name}`, import.meta.url), 'utf8');
    assert.doesNotMatch(value, /\/Users\/|\.reference\/|setup-receipt|source-bundles|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY/);
  }
  const manifest = JSON.parse(await repoText('pattern/starter/manifest.json'));
  assert.ok(manifest.payload.length > 0);
  assert.ok(manifest.payload.every(file => !file.startsWith('site/') && !file.includes('..') && !names.includes(file)));
});
