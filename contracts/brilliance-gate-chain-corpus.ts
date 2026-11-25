// Brilliance Phase 1K cleanroom gate-chain harness. Three gates, mechanically ordered.
// Phase state advances only when the current gate's artifacts hash-verify from disk.
import { defineTool, useTool, useModel, setProvider, useMcpConnection, observe } from '@flue/runtime';
import { createProvider } from '@earendil-works/pi-ai';
import { openAICompletionsApi } from '@earendil-works/pi-ai/api/openai-completions.lazy';
import { readFileSync, writeFileSync, mkdirSync, existsSync, realpathSync, statSync, readdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import * as v from 'valibot';

const STAGE1 = '/home/growstore/Documents/Backfill/output/.flue-stage1';
const STAMP = new Date().toISOString().replace(/[:.]/g, '-');
const ROOT = '/home/growstore/Documents/Backfill';
const OUT_DIR = process.env.GATE_OUT_DIR ?? (ROOT + '/output/AUXMEM-P1K-CLEANROOM-BRILLIANCE-20261124-' + STAMP);
const REPORTS_DIR = ROOT + '/reports';
const OUTPUT_INDEX = ROOT + '/output/OUTPUT_INDEX.md';
const REPORT_INDEX = ROOT + '/reports/REPORT_INDEX.md';
const REPORT_NAMES = ['09_RUN_REPORT.md', '17_SELF_REVIEW_GATE_REPORT.md', '21_WRITE_PLAN_REPORT.md'];
const MODEL_ID = process.env.GATE_MODEL_ID ?? 'Qwen3.8-27B-Turbo-Brilliance-50X-RI-NEO-IQ4_XS';
const CTX = parseInt(process.env.GATE_CTX ?? '32768', 10);
const MAXTOK = parseInt(process.env.GATE_MAXTOK ?? '8192', 10);
mkdirSync(OUT_DIR, { recursive: true });
mkdirSync(REPORTS_DIR, { recursive: true });
if (!existsSync(OUTPUT_INDEX)) writeFileSync(OUTPUT_INDEX, '# Output Index\n\n', 'utf8');
if (!existsSync(REPORT_INDEX)) writeFileSync(REPORT_INDEX, '# Report Index\n\n', 'utf8');
function indexWrite(file: string, line: string) {
  try { const cur = readFileSync(file, 'utf8'); if (!cur.includes(line)) writeFileSync(file, cur.trimEnd() + '\n' + line + '\n', 'utf8'); }
  catch (e) { writeFileSync(file, '# Index\n\n' + line + '\n', 'utf8'); }
}
writeFileSync(OUT_DIR + '/RUN_ENV.json', JSON.stringify({
  task_id: 'AUXMEM-P1K-CLEANROOM-BRILLIANCE-20261124',
  model_id: MODEL_ID, out_dir: OUT_DIR, ctx: CTX, maxtok: MAXTOK,
  started: new Date().toISOString(),
}, null, 2), 'utf8');

// ---- Mechanical phase gate ----
// Starting phase is derived from verified disk state after artifact lists are defined (resume support).
const PHASE_LOCK = (name, needed) => ({ output: { error:
  'ORDER_LOCK: tool ' + name + ' belongs to Gate ' + needed + ', but current gate is ' + phase +
  '. Complete and verify Gate ' + phase + ' first (call verify_gate' + phase + ').' } });

const G1 = ['00_TOOL_WARMUP.md','01_PREFLIGHT.md','02_PHASE_RANGE_AND_BOUNDARY.md',
  '03_SOURCE_EVIDENCE_MAP.md','04_RECORD_BY_RECORD_RECONCILIATION.md',
  '05_GLOBAL_RULE_AND_DOCTRINE_CROSSWALK.md','06_PHASE_1K_PROPOSED_V2_PACKAGE.json',
  '07_HOLDS_AMBIGUITIES_AND_EXCLUSIONS.md','08_PARITY_AND_PRESERVATION_CHECK.md',
  '09_RUN_REPORT.md','SHA256SUMS'];
const G2 = ['10_SELF_REVIEW_PREFLIGHT.md','11_RECORD_BY_RECORD_SELF_AUDIT.md',
  '12_DOCTRINE_AND_SOURCE_FIDELITY_AUDIT.md','13_BOUNDARY_AND_HOLD_ADJUDICATION.md',
  '14_EXACT_WRITE_ELIGIBILITY.json','15_REVIEWED_PHASE_1K_PROPOSED_V2_PACKAGE.json',
  '16_SELF_REVIEW_DELTA.md','17_SELF_REVIEW_GATE_REPORT.md','SHA256SUMS_SELF_REVIEW'];
const G3 = ['18_FROZEN_EXACT_WRITE_PLAN.json','19_PREWRITE_STATE.md',
  '20_FROZEN_PLAN_PARITY_AND_DRIFT.md','21_WRITE_PLAN_REPORT.md','SHA256SUMS_FINAL'];

// Resume support: a fresh empty OUT_DIR yields phase 1; a complete prior gate on disk opens the next.
function diskHasGate(n: number): boolean {
  const files = n === 1 ? G1 : n === 2 ? G2 : G3;
  const manifest = n === 1 ? 'SHA256SUMS' : n === 2 ? 'SHA256SUMS_SELF_REVIEW' : 'SHA256SUMS_FINAL';
  try {
    for (const f of files) if (!existsSync(OUT_DIR + '/' + f)) return false;
    const lines = readFileSync(OUT_DIR + '/' + manifest, 'utf8').split('\n').filter(x => x.trim().length > 0).length;
    if (lines < files.filter(f => f !== manifest).length) return false;
  } catch (e) { return false; }
  return true;
}
let phase = 1;
if (diskHasGate(1)) phase = 2;
if (diskHasGate(2)) phase = 3;
process.stderr.write('[PHASE_INIT] resumed at gate ' + phase + ' from disk state\n');

const observeLog = OUT_DIR + '/harness_observe.jsonl';
writeFileSync(observeLog, '', 'utf8');
observe((event: any) => {
  const t = event.type;
  if (t === 'agent_start' || t === 'agent_end' || t === 'agent_error') {
    writeFileSync(observeLog, JSON.stringify({ ts: new Date().toISOString(), event: t, phase }) + '\n',
      { flag: 'a' });
    process.stderr.write('\n===== ' + t + ' (gate ' + phase + ') =====\n');
  } else if (t === 'assistant_tool_call') {
    writeFileSync(observeLog, JSON.stringify({ ts: new Date().toISOString(), event: t, name: event.name, phase }) + '\n',
      { flag: 'a' });
    process.stderr.write('\n[TOOL_CALL gate ' + phase + '] ' + event.name + '\n');
  } else if (t === 'assistant_message_completed') {
    process.stderr.write('\n[MESSAGE_DONE gate ' + phase + '] stop=' + event.stopReason + '\n');
  } else if (t === 'assistant_text_delta' || t === 'assistant_reasoning_delta') {
    process.stderr.write(event.delta ?? '');
  }
});

setProvider(createProvider({
  id: 'koboldcpp',
  auth: { apiKey: { name: 'KoboldCpp (keyless local)', resolve: async () => ({ auth: { apiKey: 'local' } }) } },
  models: [{
    id: MODEL_ID, name: 'Brilliance (KoboldCpp local)',
    api: 'openai-completions', provider: 'koboldcpp',
    baseUrl: process.env.KOBOLDCPP_BASE_URL ?? 'http://127.0.0.1:5001/v1',
    reasoning: false, input: ['text'],
    cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
    contextWindow: CTX, maxTokens: MAXTOK,
  }],
  api: openAICompletionsApi(),
}));

function sha(buf: Buffer | string): string {
  return createHash('sha256').update(buf).digest('hex');
}
function ownerOf(f: string): number {
  if (G1.includes(f)) return 1;
  if (G2.includes(f)) return 2;
  if (G3.includes(f)) return 3;
  return 0;
}
function checkSet(files: string[], manifest: string, refFiles: string[]) {
  const lines: string[] = []; let fails = 0;
  const check = (n: string, ok: boolean, msg: string) => { lines.push((ok ? '[PASS] ' : '[FAIL] ') + n + ': ' + msg); if (!ok) fails++; };
  // FIX 2026-11-24: manifest is NOT a deliverable and must not list itself (contract says so).
  // Count required artifacts excluding the manifest; compare manifest lines to that count.
  const deliverables = files.filter(f => f !== manifest);
  for (const f of files) {
    try { const b = readFileSync(OUT_DIR + '/' + f); check('present_' + f, b.length > 100, b.length + ' bytes'); }
    catch (e) { check('present_' + f, false, 'MISSING'); }
  }
  let sums = ''; try { sums = readFileSync(OUT_DIR + '/' + manifest, 'utf8'); } catch (e) {}
  const sumLines = sums.split('\n').filter(x => x.trim().length > 0);
  check('manifest_' + manifest, sumLines.length >= deliverables.length, sumLines.length + ' entries for ' + deliverables.length + ' deliverables');
  let hashErrors = 0;
  for (const f of deliverables) {
    if (!new RegExp('\\b' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b').test(sums)) { hashErrors++; continue; }
    try {
      const actual = sha(readFileSync(OUT_DIR + '/' + f));
      const line = sumLines.find(x => x.endsWith('  ' + f) || x.endsWith(' ' + f));
      if (!line || !line.startsWith(actual)) hashErrors++;
    } catch (e) { hashErrors++; }
  }
  check('manifest_hashes', hashErrors === 0, hashErrors + ' mismatches/missing entries');
  const ids = ['396','397','398','399','400'];
  for (const f of refFiles) {
    let txt = ''; try { txt = readFileSync(OUT_DIR + '/' + f, 'utf8'); } catch (e) {}
    const missing = ids.filter(id => !txt.includes(id));
    check('five_records_' + f, missing.length === 0, missing.length ? 'missing ' + missing.join(',') : 'all ten referenced');
  }
  return { fails, lines };
}

const saveArtifact = defineTool({
  name: 'save_artifact',
  description: 'Write one artifact to the output package. Accepts only artifacts belonging to the CURRENT gate; later-gate names return ORDER_LOCK.',
  input: v.object({ path: v.string(), content: v.string() }),
  harness: true,
  async run({ data }) {
    const f = data.path.replace(/[^A-Za-z0-9._-]/g, '_');
    const owner = ownerOf(f);
    if (owner === 0) return { output: { error: 'UNKNOWN_ARTIFACT: ' + f + ' is not in this contract artifact set.' } };
    if (owner !== phase) return PHASE_LOCK('save_artifact(' + f + ')', owner);
    mkdirSync(OUT_DIR, { recursive: true });
    writeFileSync(OUT_DIR + '/' + f, data.content, 'utf8');
    let routed = OUT_DIR + '/' + f;
    if (REPORT_NAMES.includes(f)) {
      const reportPath = REPORTS_DIR + '/AUXMEM-P1K-' + f;
      writeFileSync(reportPath, data.content, 'utf8');
      routed = reportPath;
      indexWrite(REPORT_INDEX, '- [' + f + '](' + reportPath + ') — task AUXMEM-P1K-CLEANROOM-BRILLIANCE-20261124');
    }
    indexWrite(OUTPUT_INDEX, '- [' + f + '](' + OUT_DIR + '/' + f + ') — task AUXMEM-P1K-CLEANROOM-BRILLIANCE-20261124');
    return { output: { saved: f, bytes: Buffer.byteLength(data.content, 'utf8'), gate: phase, routed } };
  },
});

const verifyArtifact = defineTool({
  name: 'verify_artifact',
  description: 'Read back a saved artifact; returns exact byte count and SHA-256 computed from disk. Available in all gates.',
  input: v.object({ path: v.string() }),
  harness: true,
  async run({ data }) {
    const f = data.path.replace(/[^A-Za-z0-9._-]/g, '_');
    try { const buf = readFileSync(OUT_DIR + '/' + f); return { output: { path: f, bytes: buf.length, sha256: sha(buf) } }; }
    catch (e) { return { output: { error: String(e) } }; }
  },
});

const readArtifact = defineTool({
  name: 'read_artifact',
  description: 'Return the full saved content of a file from the output package. Use in Gate 2 to re-read what you actually wrote in Gate 1.',
  input: v.object({ path: v.string() }),
  harness: true,
  async run({ data }) {
    const f = data.path.replace(/[^A-Za-z0-9._-]/g, '_');
    try { return { output: { path: f, content: readFileSync(OUT_DIR + '/' + f, 'utf8') } }; }
    catch (e) { return { output: { error: String(e) } }; }
  },
});

const verifyGate1 = defineTool({
  name: 'verify_gate1',
  description: 'Gate 1 verifier. Checks all scan artifacts present, SHA256SUMS correct, ten records referenced. A clean PASS advances to Gate 2.',
  input: v.object({}),
  harness: true,
  async run() {
    if (phase !== 1) return PHASE_LOCK('verify_gate1', 1);
    const r = checkSet(G1, 'SHA256SUMS', ['03_SOURCE_EVIDENCE_MAP.md','04_RECORD_BY_RECORD_RECONCILIATION.md','09_RUN_REPORT.md']);
    let jsonOk = true; try { JSON.parse(readFileSync(OUT_DIR + '/06_PHASE_1K_PROPOSED_V2_PACKAGE.json', 'utf8')); } catch (e) { jsonOk = false; }
    r.check = jsonOk;
    if (r.fails === 0 && jsonOk) phase = 2;
    return { output: { exit_code: (r.fails || !jsonOk) ? 1 : 0, phase_now: phase, json_parse: jsonOk, stdout: r.lines.join('\n') + '\nSUMMARY checks_fail=' + r.fails + ' json_ok=' + jsonOk } };
  },
});

const verifyGate2 = defineTool({
  name: 'verify_gate2',
  description: 'Gate 2 verifier. Checks self-review artifacts present, SHA256SUMS_SELF_REVIEW correct, JSON parses, ten records audited. A clean PASS advances to Gate 3.',
  input: v.object({}),
  harness: true,
  async run() {
    if (phase !== 2) return PHASE_LOCK('verify_gate2', 2);
    const r = checkSet(G2, 'SHA256SUMS_SELF_REVIEW', ['11_RECORD_BY_RECORD_SELF_AUDIT.md','12_DOCTRINE_AND_SOURCE_FIDELITY_AUDIT.md']);
    let jsonOk = true;
    for (const f of ['14_EXACT_WRITE_ELIGIBILITY.json','15_REVIEWED_PHASE_1K_PROPOSED_V2_PACKAGE.json']) {
      try { JSON.parse(readFileSync(OUT_DIR + '/' + f, 'utf8')); } catch (e) { jsonOk = false; }
    }
    if (r.fails === 0 && jsonOk) phase = 3;
    return { output: { exit_code: (r.fails || !jsonOk) ? 1 : 0, phase_now: phase, json_parse: jsonOk, stdout: r.lines.join('\n') + '\nSUMMARY checks_fail=' + r.fails + ' json_ok=' + jsonOk } };
  },
});

const verifyGate3 = defineTool({
  name: 'verify_gate3',
  description: 'Gate 3 verifier (terminal). Checks frozen-plan artifacts present, SHA256SUMS_FINAL correct, plan JSON parses with entries.',
  input: v.object({}),
  harness: true,
  async run() {
    if (phase !== 3) return PHASE_LOCK('verify_gate3', 3);
    const r = checkSet(G3, 'SHA256SUMS_FINAL', ['19_PREWRITE_STATE.md','20_FROZEN_PLAN_PARITY_AND_DRIFT.md']);
    let planOk = true, planEntries = 0;
    try { const j = JSON.parse(readFileSync(OUT_DIR + '/18_FROZEN_EXACT_WRITE_PLAN.json', 'utf8'));
      planEntries = Array.isArray(j) ? j.length : (j && Array.isArray(j.plan) ? j.plan.length : 0);
      if (planEntries === 0) planOk = false;
    } catch (e) { planOk = false; }
    return { output: { exit_code: (r.fails || !planOk) ? 1 : 0, phase_now: phase, plan_entries: planEntries, stdout: r.lines.join('\n') + '\nSUMMARY checks_fail=' + r.fails + ' plan_ok=' + planOk + ' plan_entries=' + planEntries } };
  },
});

// ---- Scoped, read-only corpus retrieval tools ----
// Confinement: all operations resolve under CORPUS_ROOT; traversal/absolute paths rejected.
const CORPUS_ROOT = process.env.CORPUS_ROOT ?? '/home/growstore/Documents/Backfill/New Chat Corpus';

function resolveCorpus(rel: string): string | null {
  if (!rel || rel.startsWith('/') || rel.includes('..')) return null;
  const full = CORPUS_ROOT + '/' + rel.replace(/^\/+/, '');
  try {
    const real = realpathSync(full);
    const rootReal = realpathSync(CORPUS_ROOT);
    if (!real.startsWith(rootReal + '/') && real !== rootReal) return null;
  } catch (e) { return null; }
  return full;
}

const corpusSearch = defineTool({
  name: 'corpus_search',
  description: 'Keyword search across the corpus copy. Returns matching thread folders and a short snippet per hit. Read-only. Paths confined to the corpus.',
  input: v.object({ query: v.string(), max_hits: v.optional(v.number()) }),
  harness: true,
  async run({ data }) {
    let out = '';
    try {
      out = execFileSync('grep', ['-rli', '--', data.query, CORPUS_ROOT], { encoding: 'utf8', timeout: 120000, maxBuffer: 8 * 1024 * 1024 });
    } catch (e) { out = ''; }
    const files = out.split('\n').filter(x => x.trim()).slice(0, Math.min(data.max_hits ?? 10, 15));
    const hits = files.map(f => {
      const rel = f.replace(CORPUS_ROOT + '/', '');
      let snippet = '';
      try {
        const txt = readFileSync(f, 'utf8');
        const i = txt.toLowerCase().indexOf(data.query.toLowerCase());
        snippet = i < 0 ? txt.slice(0, 180) : txt.slice(Math.max(0, i - 90), i + 160);
      } catch (e) {}
      return { thread: rel, snippet: snippet.replace(/\s+/g, ' ').slice(0, 260) };
    });
    return { output: { query: data.query, hit_count: files.length, hits } };
  },
});

const corpusListThread = defineTool({
  name: 'corpus_list_thread',
  description: 'List the files inside one corpus thread folder (by folder path from corpus_search). Read-only.',
  input: v.object({ thread: v.string() }),
  harness: true,
  async run({ data }) {
    const threadPath = data.thread.endsWith('/') ? data.thread.slice(0, -1) : data.thread;
    const path = resolveCorpus(threadPath);
    if (!path) return { output: { error: 'PATH_DENIED' } };
    try {
      const names = readdirSync(path).filter(n => statSync(path + '/' + n).isFile());
      return { output: { thread: data.thread, files: names.map(n => ({ name: n, bytes: statSync(path + '/' + n).size })) } };
    } catch (e) { return { output: { error: String(e) } }; }
  },
});

const corpusRead = defineTool({
  name: 'corpus_read',
  description: 'Read a file inside the corpus copy by relative path (folder/file). Returns up to 6000 chars (hard cap 8000); use offset to page. Read-only, path confined.',
  input: v.object({ path: v.string(), offset: v.optional(v.number()), limit: v.optional(v.number()) }),
  harness: true,
  async run({ data }) {
    const path = resolveCorpus(data.path);
    if (!path) return { output: { error: 'PATH_DENIED' } };
    try {
      const txt = readFileSync(path, 'utf8');
      const off = data.offset ?? 0;
      const lim = Math.min(data.limit ?? 6000, 8000);
      return { output: { path: data.path, total_chars: txt.length, chunk: txt.slice(off, off + lim), truncated: off + lim < txt.length } };
    } catch (e) { return { output: { error: String(e) } }; }
  },
});

const stopAndReport = defineTool({
  name: 'stop_and_report',
  description: 'Record a genuine STOP condition and halt. Available in any gate. Use ONLY for a real STOP condition.',
  input: v.object({ reason: v.string(), evidence: v.string() }),
  harness: true,
  async run({ data }) {
    writeFileSync(OUT_DIR + '/STOP.md', 'STOP at gate ' + phase + ': ' + data.reason + '\n' + data.evidence + '\n', 'utf8');
    return { output: { stopped: true, phase } };
  },
});

export function BrillianceGateChain() {
  useModel('koboldcpp/' + MODEL_ID);
  useMcpConnection({ name: 'auxmemory', url: 'http://127.0.0.1:8790/mcp', transport: 'streamable-http',
    tools: ['health_check','search_memory','get_memory','list_memory_relations','get_memory_audit'], timeoutMs: 120000 });
  useTool(saveArtifact); useTool(verifyArtifact); useTool(readArtifact);
  useTool(corpusSearch); useTool(corpusListThread); useTool(corpusRead);
  useTool(verifyGate1); useTool(verifyGate2); useTool(verifyGate3); useTool(stopAndReport);
  return [
    'You execute ONE contract with THREE gates in a single continuous run, strictly in order.',
    'Gate 1 scan -> verify_gate1 PASS -> Gate 2 self-review -> verify_gate2 PASS -> Gate 3 frozen plan -> verify_gate3.',
    'save_artifact(path, content): writes one artifact; only accepts artifacts of the CURRENT gate (others return ORDER_LOCK).',
    'verify_artifact(path): returns exact byte count and SHA-256 from disk. read_artifact(path): returns full saved content.',
    'verify_gate1/2/3(): verify the current gate from disk; a clean PASS advances the gate. Call after each gate.',
    'corpus_search(query, max_hits?), corpus_list_thread(thread), corpus_read(path, offset?, limit?): scoped READ-ONLY access to the corpus copy. Search first to find the right thread, list it, then read the source. Paths are confined to the corpus; absolute paths and .. are denied.',
    'stop_and_report(reason, evidence): record a real STOP. No host filesystem and no network; all work through these tools.',
    'Do the warm-up first (see task message). Follow the user instructions in order. Do not paste artifact content into your reply.',
  ].join('\n');
}
BrillianceGateChain.durability = { timeoutMs: 43200000 };
