const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const Module = require('node:module');
const ts = require('typescript');
const { test } = require('node:test');

function load(relative) {
  const filename = path.resolve(__dirname, '../src/lib', relative);
  const code = ts.transpileModule(fs.readFileSync(filename, 'utf8'), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  }).outputText;
  const mod = new Module(filename, module);
  mod._compile(code, filename);
  return mod.exports;
}
const { streamMessage } = load('assistant-api.ts');
const { loadAllSessions } = load('conversation-store.ts');
const encoder = new TextEncoder();
const collect = async () => { const result = []; for await (const e of streamMessage({message:'test'})) result.push(e); return result; };

test('done completes even when proxy leaves connection open; split CRLF parses', async (t) => {
  let cancelled = false;
  t.mock.method(globalThis, 'fetch', async () => new Response(new ReadableStream({
    start(c) {
      for (const s of ['event: token\r', '\ndata: {"text":"Hello"}\r', '\n\r', '\nevent: done\ndata: {}\n\n']) c.enqueue(encoder.encode(s));
    }, cancel() { cancelled = true; },
  }), {headers:{'content-type':'text/event-stream'}}));
  assert.deepEqual((await collect()).map(e => e.type), ['token','done']);
  assert.equal(cancelled, true);
});

test('truncated stream is an explicit error', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('event: token\ndata: {"text":"Partial"}\n\n', {headers:{'content-type':'text/event-stream'}}));
  await assert.rejects(collect(), e => e.code === 'stream_interrupted');
});

test('HTML proxy response cannot silently become an empty answer', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('<html>unavailable</html>', {headers:{'content-type':'text/html'}}));
  await assert.rejects(collect(), e => e.code === 'invalid_stream');
});

test('stalled response times out and aborts request', async (t) => {
  const nativeTimeout = globalThis.setTimeout;
  t.mock.method(globalThis, 'setTimeout', (fn, ms) => nativeTimeout(fn, ms === 60000 ? 10 : ms));
  let aborted = false;
  t.mock.method(globalThis, 'fetch', async (_url, {signal}) => new Response(new ReadableStream({
    start(c) { signal.addEventListener('abort', () => { aborted = true; c.error(new DOMException('Aborted','AbortError')); }); },
  }), {headers:{'content-type':'text/event-stream'}}));
  await assert.rejects(collect(), e => e.code === 'stream_timeout');
  assert.equal(aborted, true);
});

test('reload preserves partial reply but clears abandoned typing state', () => {
  globalThis.window = {};
  globalThis.localStorage = {getItem: () => JSON.stringify([{id:'session',messages:[
    {id:'old',sender:'bot',text:'Completed',isStreaming:false},
    {id:'pending',sender:'bot',text:'Partial',isStreaming:true},
  ]}])};
  try {
    const messages = loadAllSessions()[0].messages;
    assert.equal(messages[0].text, 'Completed');
    assert.equal(messages[1].isStreaming, false);
    assert.equal(messages[1].isError, true);
    assert.match(messages[1].text, /^Partial/);
    assert.match(messages[1].text, /Response interrupted/);
  } finally { delete globalThis.window; delete globalThis.localStorage; }
});
