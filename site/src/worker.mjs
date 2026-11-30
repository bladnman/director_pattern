const REPO_SOURCE = 'https://github.com/bladnman/director_pattern';
const INFO_REFS_URL = `${REPO_SOURCE}/info/refs?service=git-upload-pack`;
const RAW_BASE_URL = 'https://raw.githubusercontent.com/bladnman/director_pattern';
const UPSTREAM_USER_AGENT = 'Director-Pattern-site-version';
const UPSTREAM_TIMEOUT_MS = 4000;
const MAX_UPSTREAM_BYTES = 65536;
const VERSION_CACHE_CONTROL = 'public, max-age=60, s-maxage=60';
const NO_STORE_CACHE_CONTROL = 'no-store';
const SHA_RE = /^[0-9a-f]{40}$/;
const STARTER_REVISION_RE = /^[0-9A-Za-z._-]{1,32}$/;

// Only an explicit Markdown preference changes the root representation.
export function prefersMarkdown(accept = '') {
  const ranges = accept.toLowerCase().split(',').map(part => {
    const [type, ...params] = part.trim().split(';');
    const value = params.find(param => param.trim().startsWith('q='));
    const parsed = value === undefined ? 1 : Number(value.trim().slice(2));
    return { type, q: Number.isFinite(parsed) && parsed >= 0 && parsed <= 1 ? parsed : 0 };
  });
  const markdown = ranges.find(range => range.type === 'text/markdown');
  if (!markdown || markdown.q === 0) return false;
  const html = ranges.find(range => range.type === 'text/html')
    ?? ranges.find(range => range.type === 'text/*')
    ?? ranges.find(range => range.type === '*/*');
  return markdown.q >= (html?.q ?? 0);
}

function jsonHeaders(cacheControl, extra = {}) {
  return new Headers({
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': cacheControl,
    'X-Content-Type-Options': 'nosniff',
    ...extra,
  });
}

/**
 * Read a 200 upstream response up to maxBytes, failing closed on other statuses or oversized payloads.
 */
export async function readBoundedBytes(response, maxBytes = MAX_UPSTREAM_BYTES) {
  if (response.status !== 200) {
    await response.body?.cancel?.().catch(() => {});
    throw new Error(`Unexpected upstream HTTP status ${response.status}`);
  }
  const contentLength = response.headers.get('content-length');
  if (contentLength !== null) {
    const trimmed = contentLength.trim();
    if (/^\d+$/.test(trimmed) && Number(trimmed) > maxBytes) {
      await response.body?.cancel?.().catch(() => {});
      throw new Error('Upstream response exceeds byte limit');
    }
  }
  if (!response.body) {
    if (typeof response.arrayBuffer === 'function') {
      const bytes = new Uint8Array(await response.arrayBuffer());
      if (bytes.byteLength > maxBytes) {
        throw new Error('Upstream response exceeds byte limit');
      }
      return bytes;
    }
    return new Uint8Array(0);
  }

  const reader = response.body.getReader();
  const chunks = [];
  let total = 0;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      if (!(value instanceof Uint8Array) || value.byteLength === 0) continue;
      total += value.byteLength;
      if (total > maxBytes) {
        await reader.cancel().catch(() => {});
        throw new Error('Upstream response exceeds byte limit');
      }
      chunks.push(value);
    }
  } finally {
    reader.releaseLock();
  }

  const combined = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    combined.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return combined;
}

/**
 * Parse a Git smart-HTTP git-upload-pack pkt-line advertisement and return the lowercase 40-hex SHA for refs/heads/main.
 */
export function parseGitUploadPackRefs(input) {
  const bytes = input instanceof Uint8Array ? input : new Uint8Array(input);
  const decoder = new TextDecoder('utf-8');
  let offset = 0;
  let sawPacket = false;
  let mainSha = null;

  while (offset < bytes.length) {
    if (offset + 4 > bytes.length) {
      throw new Error('Truncated pkt-line header');
    }
    const lenHex = decoder.decode(bytes.subarray(offset, offset + 4));
    if (!/^[0-9a-fA-F]{4}$/.test(lenHex)) {
      throw new Error('Invalid pkt-line length prefix');
    }
    const len = Number.parseInt(lenHex, 16);
    offset += 4;
    sawPacket = true;

    if (len === 0) {
      continue;
    }
    if (len < 4) {
      throw new Error(`Unsupported pkt-line packet length ${lenHex}`);
    }
    const payloadLen = len - 4;
    if (offset + payloadLen > bytes.length) {
      throw new Error('Truncated pkt-line payload');
    }
    const payload = decoder.decode(bytes.subarray(offset, offset + payloadLen));
    offset += payloadLen;

    if (payload.startsWith('#')) {
      continue;
    }
    const line = payload.endsWith('\n') ? payload.slice(0, -1) : payload;
    const nulIdx = line.indexOf('\0');
    const refPart = nulIdx === -1 ? line : line.slice(0, nulIdx);
    const spaceIdx = refPart.indexOf(' ');
    if (spaceIdx === -1) {
      throw new Error('Malformed ref pkt-line');
    }
    const oid = refPart.slice(0, spaceIdx);
    const refName = refPart.slice(spaceIdx + 1);
    if (!SHA_RE.test(oid)) {
      throw new Error('Invalid ref SHA');
    }
    if (refName === 'refs/heads/main') {
      if (oid === '0'.repeat(40)) {
        throw new Error('Null SHA for refs/heads/main');
      }
      if (mainSha !== null) {
        throw new Error('Duplicate refs/heads/main');
      }
      mainSha = oid;
    }
  }

  if (!sawPacket || !mainSha) {
    throw new Error('refs/heads/main not found');
  }
  return mainSha;
}

/**
 * Fetch and validate current starter version metadata from GitHub non-API refs and SHA-pinned manifest.
 */
export async function fetchVersionMetadata(upstreamFetch = (input, init) => globalThis.fetch(input, init)) {
  const headers = { 'User-Agent': UPSTREAM_USER_AGENT };
  const refsResponse = await upstreamFetch(INFO_REFS_URL, {
    headers,
    signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS),
  });
  const refsBytes = await readBoundedBytes(refsResponse);
  const sourceSha = parseGitUploadPackRefs(refsBytes);

  const manifestUrl = `${RAW_BASE_URL}/${sourceSha}/pattern/starter/manifest.json`;
  const manifestResponse = await upstreamFetch(manifestUrl, {
    headers,
    signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS),
  });
  const manifestBytes = await readBoundedBytes(manifestResponse);
  const manifestText = new TextDecoder('utf-8', { fatal: true }).decode(manifestBytes);
  const manifest = JSON.parse(manifestText);
  if (!manifest || typeof manifest !== 'object' || Array.isArray(manifest)) {
    throw new Error('Manifest must be a JSON object');
  }
  if (manifest.format !== 'director-flat-starter') {
    throw new Error('Unexpected starter manifest format');
  }
  if (typeof manifest.starter_version !== 'number' || !Number.isFinite(manifest.starter_version)) {
    throw new Error('Invalid starter_version');
  }
  if (typeof manifest.starter_revision !== 'string' || !STARTER_REVISION_RE.test(manifest.starter_revision)) {
    throw new Error('Invalid starter_revision');
  }

  return {
    schema_version: 1,
    source: REPO_SOURCE,
    source_sha: sourceSha,
    starter_version: manifest.starter_version,
    starter_revision: manifest.starter_revision,
  };
}

/**
 * Serve GET/HEAD /version.json with Cloudflare edge caching and non-cached 502 error handling.
 */
export async function handleVersionRequest(request, ctx, deps = {}) {
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return new Response(JSON.stringify({ error: 'Method not allowed' }), {
      status: 405,
      headers: jsonHeaders(NO_STORE_CACHE_CONTROL, { Allow: 'GET, HEAD' }),
    });
  }

  const url = new URL(request.url);
  const cacheKey = new Request(new URL('/version.json', url.origin).toString(), { method: 'GET' });
  const cache = 'cache' in deps ? deps.cache : globalThis.caches?.default;

  if (cache) {
    let cached;
    try {
      cached = await cache.match(cacheKey);
    } catch {
      cached = undefined;
    }
    if (cached) {
      const headers = new Headers(cached.headers);
      if (request.method === 'HEAD') {
        return new Response(null, { status: cached.status, statusText: cached.statusText, headers });
      }
      const cloned = cached.clone();
      return new Response(cloned.body, { status: cloned.status, statusText: cloned.statusText, headers });
    }
  }

  try {
    const payload = await fetchVersionMetadata(deps.upstreamFetch);
    const headers = jsonHeaders(VERSION_CACHE_CONTROL);
    const getResponse = new Response(`${JSON.stringify(payload, null, 2)}\n`, { status: 200, headers });
    if (cache) {
      const putPromise = Promise.resolve(cache.put(cacheKey, getResponse.clone())).catch(() => {});
      if (ctx?.waitUntil) {
        ctx.waitUntil(putPromise);
      } else {
        await putPromise;
      }
    }
    if (request.method === 'HEAD') {
      return new Response(null, { status: 200, headers });
    }
    return getResponse;
  } catch {
    const headers = jsonHeaders(NO_STORE_CACHE_CONTROL);
    return new Response(
      request.method === 'HEAD' ? null : JSON.stringify({ error: 'Upstream version metadata unavailable' }),
      { status: 502, headers }
    );
  }
}

export default {
  async fetch(request, env, ctx, deps) {
    const url = new URL(request.url);
    if (url.pathname === '/version.json') {
      return handleVersionRequest(request, ctx, deps);
    }
    if (url.pathname !== '/' || !['GET', 'HEAD'].includes(request.method)) return env.ASSETS.fetch(request);
    const markdown = prefersMarkdown(request.headers.get('accept') ?? '');
    if (markdown) url.pathname = '/install.md';
    const asset = await env.ASSETS.fetch(new Request(url, request));
    const headers = new Headers(asset.headers);
    const vary = headers.get('Vary');
    headers.set('Vary', vary ? `${vary}, Accept` : 'Accept');
    headers.set('Link', '</install.md>; rel="alternate"; type="text/markdown"');
    headers.set('Cache-Control', 'public, max-age=300');
    if (markdown) {
      headers.set('Content-Type', 'text/markdown; charset=utf-8');
      headers.set('Content-Location', '/install.md');
    }
    return new Response(request.method === 'HEAD' ? null : asset.body, {
      status: asset.status, statusText: asset.statusText, headers
    });
  }
};
