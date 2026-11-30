import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import worker, { parseGitUploadPackRefs, readBoundedBytes } from '../src/worker.mjs';

const VALID_SHA = '0123456789abcdef0123456789abcdef01234567';
const REPO_URL = 'https://github.com/bladnman/director_pattern';
const INFO_REFS_URL = `${REPO_URL}/info/refs?service=git-upload-pack`;
const RAW_MANIFEST_URL = `https://raw.githubusercontent.com/bladnman/director_pattern/${VALID_SHA}/pattern/starter/manifest.json`;

function pktLine(text) {
  const payload = Buffer.from(text, 'utf8');
  const total = payload.byteLength + 4;
  return Buffer.concat([Buffer.from(total.toString(16).padStart(4, '0'), 'ascii'), payload]);
}

function encodeUploadPackRefs(lines, { includeServiceHeader = true } = {}) {
  const parts = [];
  if (includeServiceHeader) {
    parts.push(pktLine('# service=git-upload-pack\n'));
    parts.push(Buffer.from('0000', 'ascii'));
  }
  for (const line of lines) parts.push(pktLine(line));
  parts.push(Buffer.from('0000', 'ascii'));
  return Buffer.concat(parts);
}

function createMockCache() {
  const store = new Map();
  let matchCount = 0;
  let putCount = 0;
  return {
    get matchCount() { return matchCount; },
    get putCount() { return putCount; },
    async match(request) {
      matchCount += 1;
      assert.equal(request.method, 'GET');
      const hit = store.get(request.url);
      return hit ? hit.clone() : undefined;
    },
    async put(request, response) {
      putCount += 1;
      assert.equal(request.method, 'GET');
      store.set(request.url, response.clone());
    },
  };
}

function createMockContext() {
  const promises = [];
  return {
    waitUntil(promise) { promises.push(promise); },
    async flush() { await Promise.all(promises); },
    get count() { return promises.length; },
  };
}

function createSuccessUpstream({
  sha = VALID_SHA,
  refsBody,
  manifestBody = JSON.stringify({
    format: 'director-flat-starter',
    starter_version: 3,
    starter_revision: '3.13',
    state_schema: 2,
    state_format: 'director-request-bundles',
    payload: ['START.md'],
  }),
} = {}) {
  const calls = [];
  const defaultRefs = encodeUploadPackRefs([
    `${sha} HEAD\0multi_ack thin-pack symref=HEAD:refs/heads/main agent=git/2.0\n`,
    `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa refs/heads/main-old\n`,
    `${sha} refs/heads/main\n`,
    `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb refs/tags/v1.1.0\n`,
    `cccccccccccccccccccccccccccccccccccccccc refs/tags/v1.1.0^{}\n`,
  ]);
  const upstreamFetch = async (url, init) => {
    calls.push({ url, init });
    assert.equal(init?.headers?.['User-Agent'], 'Director-Pattern-site-version');
    assert.ok(init?.signal instanceof AbortSignal);
    if (url === INFO_REFS_URL) {
      return new Response(refsBody ?? defaultRefs, { status: 200 });
    }
    if (url === `https://raw.githubusercontent.com/bladnman/director_pattern/${sha}/pattern/starter/manifest.json`) {
      return new Response(manifestBody, { status: 200 });
    }
    throw new Error(`Unexpected upstream URL: ${url}`);
  };
  return { upstreamFetch, calls };
}

const unusedAssets = {
  ASSETS: {
    fetch: async () => {
      throw new Error('ASSETS.fetch should not be called for /version.json');
    },
  },
};

test('wrangler.jsonc routes root and /version.json to Worker before static assets', async () => {
  const wrangler = JSON.parse(await readFile(new URL('../wrangler.jsonc', import.meta.url), 'utf8'));
  assert.equal(wrangler.name, 'director-pattern-site');
  assert.deepEqual(wrangler.assets.run_worker_first, ['/', '/version.json']);
});

test('GET /version.json resolves pkt-line refs and SHA-pinned manifest with exact JSON schema and headers', async () => {
  const { upstreamFetch, calls } = createSuccessUpstream();
  const cache = createMockCache();
  const ctx = createMockContext();

  const response = await worker.fetch(
    new Request('https://director.metal-sole.com/version.json', { method: 'GET' }),
    unusedAssets,
    ctx,
    { upstreamFetch, cache },
  );
  await ctx.flush();

  assert.equal(response.status, 200);
  assert.equal(response.headers.get('Content-Type'), 'application/json; charset=utf-8');
  assert.equal(response.headers.get('Cache-Control'), 'public, max-age=60, s-maxage=60');
  assert.equal(response.headers.get('X-Content-Type-Options'), 'nosniff');
  assert.deepEqual(await response.json(), {
    schema_version: 1,
    source: REPO_URL,
    source_sha: VALID_SHA,
    starter_version: 3,
    starter_revision: '3.13',
  });
  assert.equal(calls.length, 2);
  assert.equal(calls[0].url, INFO_REFS_URL);
  assert.equal(calls[1].url, RAW_MANIFEST_URL);
  assert.equal(ctx.count, 1);
  assert.equal(cache.putCount, 1);
});

test('pkt-line parser handles first-ref capabilities, non-ASCII refs, optional LF, and malformed framing', () => {
  const firstRefCaps = encodeUploadPackRefs([
    `${VALID_SHA} refs/heads/main\0multi_ack thin-pack agent=git/2.0\n`,
    `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb refs/tags/v1.1.0^{}\n`,
  ]);
  assert.equal(parseGitUploadPackRefs(firstRefCaps), VALID_SHA);

  const nonAsciiBeforeMain = encodeUploadPackRefs([
    `1111111111111111111111111111111111111111 refs/heads/café\n`,
    `${VALID_SHA} refs/heads/main`,
  ], { includeServiceHeader: false });
  assert.equal(parseGitUploadPackRefs(nonAsciiBeforeMain), VALID_SHA);

  const malformedCases = [
    Buffer.alloc(0),
    Buffer.from('<!doctype html><html></html>', 'utf8'),
    Buffer.from('001', 'utf8'),
    Buffer.from('zzzz', 'utf8'),
    Buffer.from('0001', 'utf8'),
    Buffer.from('0003', 'utf8'),
    Buffer.from('0010abcdef', 'utf8'),
    encodeUploadPackRefs([`${VALID_SHA.toUpperCase()} refs/heads/main\n`]),
    encodeUploadPackRefs([`${'0'.repeat(40)} refs/heads/main\n`]),
    encodeUploadPackRefs([
      `1111111111111111111111111111111111111111 refs/heads/main-copy\n`,
      `2222222222222222222222222222222222222222 refs/heads/main^{}\n`,
    ]),
    encodeUploadPackRefs([
      `${VALID_SHA} refs/heads/main\n`,
      `1111111111111111111111111111111111111111 refs/heads/main\n`,
    ]),
    encodeUploadPackRefs(['ERR repository unavailable\n']),
  ];
  for (const bytes of malformedCases) {
    assert.throws(() => parseGitUploadPackRefs(bytes));
  }
});

test('HEAD /version.json returns empty body with headers and caches GET representation', async () => {
  const { upstreamFetch, calls } = createSuccessUpstream();
  const cache = createMockCache();
  const ctx = createMockContext();

  const headResponse = await worker.fetch(
    new Request('https://director.metal-sole.com/version.json', { method: 'HEAD' }),
    unusedAssets,
    ctx,
    { upstreamFetch, cache },
  );
  await ctx.flush();

  assert.equal(headResponse.status, 200);
  assert.equal(headResponse.headers.get('Content-Type'), 'application/json; charset=utf-8');
  assert.equal(headResponse.headers.get('Cache-Control'), 'public, max-age=60, s-maxage=60');
  assert.equal(headResponse.headers.get('X-Content-Type-Options'), 'nosniff');
  assert.equal(await headResponse.text(), '');
  assert.equal(calls.length, 2);
  assert.equal(cache.putCount, 1);

  const getFromCache = await worker.fetch(
    new Request('https://director.metal-sole.com/version.json', { method: 'GET' }),
    unusedAssets,
    ctx,
    { upstreamFetch, cache },
  );
  assert.equal(getFromCache.status, 200);
  assert.equal(calls.length, 2);
  assert.equal((await getFromCache.json()).starter_revision, '3.13');
});

test('disallowed methods on /version.json return 405 Allow: GET, HEAD without upstream or cache touches', async () => {
  const cache = createMockCache();
  let upstreamCalls = 0;
  const upstreamFetch = async () => {
    upstreamCalls += 1;
    throw new Error('upstreamFetch should not be called');
  };

  for (const method of ['POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS']) {
    const response = await worker.fetch(
      new Request('https://director.metal-sole.com/version.json', { method }),
      unusedAssets,
      undefined,
      { upstreamFetch, cache },
    );
    assert.equal(response.status, 405, method);
    assert.equal(response.headers.get('Allow'), 'GET, HEAD', method);
    assert.equal(response.headers.get('Cache-Control'), 'no-store', method);
    assert.equal(response.headers.get('X-Content-Type-Options'), 'nosniff', method);
    assert.equal(response.headers.get('Content-Type'), 'application/json; charset=utf-8', method);
  }
  assert.equal(upstreamCalls, 0);
  assert.equal(cache.matchCount, 0);
  assert.equal(cache.putCount, 0);
});

test('edge cache hit avoids second upstream fetch across query variants, GET/HEAD, and globalThis.caches', async () => {
  const { upstreamFetch, calls } = createSuccessUpstream();
  const cache = createMockCache();
  const originalDescriptor = Object.getOwnPropertyDescriptor(globalThis, 'caches');
  Object.defineProperty(globalThis, 'caches', {
    configurable: true,
    writable: true,
    value: { default: cache },
  });

  try {
    const ctx1 = createMockContext();
    const res1 = await worker.fetch(
      new Request('https://director.metal-sole.com/version.json?ignored=1', { method: 'GET' }),
      unusedAssets,
      ctx1,
      { upstreamFetch },
    );
    await ctx1.flush();
    assert.equal(res1.status, 200);
    assert.equal(calls.length, 2);
    const body1 = await res1.json();

    const res2 = await worker.fetch(
      new Request('https://director.metal-sole.com/version.json', { method: 'GET' }),
      unusedAssets,
      createMockContext(),
      { upstreamFetch },
    );
    assert.equal(res2.status, 200);
    assert.equal(res2.headers.get('Cache-Control'), 'public, max-age=60, s-maxage=60');
    assert.equal(res2.headers.get('X-Content-Type-Options'), 'nosniff');
    assert.deepEqual(await res2.json(), body1);
    assert.equal(calls.length, 2);

    const res3 = await worker.fetch(
      new Request('https://director.metal-sole.com/version.json', { method: 'HEAD' }),
      unusedAssets,
      createMockContext(),
      { upstreamFetch },
    );
    assert.equal(res3.status, 200);
    assert.equal(res3.headers.get('Content-Type'), 'application/json; charset=utf-8');
    assert.equal(await res3.text(), '');
    assert.equal(calls.length, 2);
  } finally {
    if (originalDescriptor) {
      Object.defineProperty(globalThis, 'caches', originalDescriptor);
    } else {
      delete globalThis.caches;
    }
  }
});

test('readBoundedBytes accepts 65536 bytes and rejects payloads exceeding 65536 bytes', async () => {
  const exact = new Uint8Array(65536).fill(0x61);
  const exactBytes = await readBoundedBytes(new Response(exact, { status: 200 }));
  assert.equal(exactBytes.byteLength, 65536);

  const oversized = new ReadableStream({
    start(controller) {
      controller.enqueue(new Uint8Array(40000).fill(0x61));
      controller.enqueue(new Uint8Array(25537).fill(0x62));
      controller.close();
    },
  });
  await assert.rejects(() => readBoundedBytes(new Response(oversized, { status: 200 })), /byte limit/);
  await assert.rejects(
    () => readBoundedBytes(new Response('ok', { status: 200, headers: { 'Content-Length': '65537' } })),
    /byte limit/,
  );
});

test('upstream, timeout, malformed ref, and malformed manifest failures return 502 no-store and are not cached', async () => {
  const baseManifest = {
    format: 'director-flat-starter',
    starter_version: 3,
    starter_revision: '3.13',
  };
  const validRefs = encodeUploadPackRefs([`${VALID_SHA} refs/heads/main\n`]);
  const failureCases = [
    ['network error on refs', async () => { throw new Error('network error'); }],
    ['timeout error on manifest', async url => {
      if (url === INFO_REFS_URL) return new Response(validRefs, { status: 200 });
      throw new DOMException('The operation was aborted due to timeout', 'TimeoutError');
    }],
    ['HTTP 503 on refs', async () => new Response('unavailable', { status: 503 })],
    ['HTTP 204 on refs', async () => new Response(null, { status: 204 })],
    ['HTTP 404 on manifest', async url => (
      url === INFO_REFS_URL ? new Response(validRefs, { status: 200 }) : new Response('missing', { status: 404 })
    )],
    ['oversized refs', async () => new Response(new Uint8Array(65537), { status: 200 })],
    ['oversized manifest', async url => (
      url === INFO_REFS_URL
        ? new Response(validRefs, { status: 200 })
        : new Response(new Uint8Array(65537), { status: 200 })
    )],
    ['malformed refs', async () => new Response('<html>error</html>', { status: 200 })],
    ['invalid JSON manifest', async url => (
      url === INFO_REFS_URL ? new Response(validRefs, { status: 200 }) : new Response('{bad json', { status: 200 })
    )],
    ['array JSON manifest', async url => (
      url === INFO_REFS_URL ? new Response(validRefs, { status: 200 }) : new Response('[]', { status: 200 })
    )],
    ['wrong manifest format', async url => (
      url === INFO_REFS_URL
        ? new Response(validRefs, { status: 200 })
        : new Response(JSON.stringify({ ...baseManifest, format: 'other' }), { status: 200 })
    )],
    ['non-number starter_version', async url => (
      url === INFO_REFS_URL
        ? new Response(validRefs, { status: 200 })
        : new Response(JSON.stringify({ ...baseManifest, starter_version: '3' }), { status: 200 })
    )],
    ['empty starter_revision', async url => (
      url === INFO_REFS_URL
        ? new Response(validRefs, { status: 200 })
        : new Response(JSON.stringify({ ...baseManifest, starter_revision: '' }), { status: 200 })
    )],
    ['unsafe starter_revision characters', async url => (
      url === INFO_REFS_URL
        ? new Response(validRefs, { status: 200 })
        : new Response(JSON.stringify({ ...baseManifest, starter_revision: '3.13/bad' }), { status: 200 })
    )],
    ['overlong starter_revision', async url => (
      url === INFO_REFS_URL
        ? new Response(validRefs, { status: 200 })
        : new Response(JSON.stringify({ ...baseManifest, starter_revision: 'x'.repeat(33) }), { status: 200 })
    )],
  ];

  for (const [label, upstreamFetch] of failureCases) {
    const cache = createMockCache();
    const ctx = createMockContext();
    const res = await worker.fetch(
      new Request('https://director.metal-sole.com/version.json', { method: 'GET' }),
      unusedAssets,
      ctx,
      { upstreamFetch, cache },
    );
    await ctx.flush();
    assert.equal(res.status, 502, label);
    assert.equal(res.headers.get('Content-Type'), 'application/json; charset=utf-8', label);
    assert.equal(res.headers.get('Cache-Control'), 'no-store', label);
    assert.equal(res.headers.get('X-Content-Type-Options'), 'nosniff', label);
    assert.equal(await res.text(), '{"error":"Upstream version metadata unavailable"}', label);
    assert.equal(cache.putCount, 0, label);
  }

  const cache = createMockCache();
  let attempt = 0;
  const flakyUpstream = async (url, init) => {
    attempt += 1;
    if (attempt === 1) return new Response('bad gateway', { status: 502 });
    return createSuccessUpstream().upstreamFetch(url, init);
  };
  const failedHead = await worker.fetch(
    new Request('https://director.metal-sole.com/version.json', { method: 'HEAD' }),
    unusedAssets,
    createMockContext(),
    { upstreamFetch: flakyUpstream, cache },
  );
  assert.equal(failedHead.status, 502);
  assert.equal(failedHead.headers.get('Cache-Control'), 'no-store');
  assert.equal(await failedHead.text(), '');
  assert.equal(cache.putCount, 0);

  const recoveredGet = await worker.fetch(
    new Request('https://director.metal-sole.com/version.json', { method: 'GET' }),
    unusedAssets,
    createMockContext(),
    { upstreamFetch: flakyUpstream, cache },
  );
  assert.equal(recoveredGet.status, 200);
  assert.equal(cache.putCount, 1);
});
