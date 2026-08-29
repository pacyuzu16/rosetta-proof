// Standalone JavaScript execution runner.
//
// Mirror image of runners/py_runner.py -- the tag vocabulary must stay
// identical or the comparator will report phantom divergences.
//
// Protocol:
//   stdin <- JSON {module_path, fn, cases, out_path}
//   file  -> JSON [{ok:true, value:<tagged>} | {ok:false, error:{...}}, ...]

import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const TAG = "$";

// How a Python int arrives on the JS side.
//   "number" (default) - what idiomatic JS actually receives. Large values
//                        lose precision silently, which is the failure class
//                        this whole project exists to catch.
//   "bigint"           - for translations that are deliberately BigInt-aware.
//   "auto"             - number when exactly representable, else BigInt.
// Defaulting to "auto" was a mistake: it turned silent precision loss into a
// loud `Cannot mix BigInt` TypeError and hid the real bug. See CHANGELOG.
let INT_POLICY = "number";
const _buf = new ArrayBuffer(8);
const _dv = new DataView(_buf);

function f64bits(x) {
  if (Number.isNaN(x)) return "7ff8000000000000"; // canonical NaN
  _dv.setFloat64(0, x, false);
  let s = "";
  for (let i = 0; i < 8; i++) s += _dv.getUint8(i).toString(16).padStart(2, "0");
  return s;
}

function bitsToF64(hex) {
  for (let i = 0; i < 8; i++) _dv.setUint8(i, parseInt(hex.slice(i * 2, i * 2 + 2), 16));
  return _dv.getFloat64(0, false);
}

function encode(v, depth = 0) {
  if (depth > 64) throw new Error("value nested too deeply to encode");
  if (v === null) return null;
  if (v === undefined) return { [TAG]: "undef" };
  const t = typeof v;
  if (t === "boolean" || t === "string") return v;
  if (t === "number") return { [TAG]: "f64", v: f64bits(v) };
  if (t === "bigint") return { [TAG]: "int", v: v.toString() };
  if (t === "function") return { [TAG]: "opaque", v: "function", repr: String(v).slice(0, 200) };
  if (t === "symbol") return { [TAG]: "opaque", v: "symbol", repr: String(v).slice(0, 200) };
  if (Array.isArray(v)) return { [TAG]: "list", v: v.map((x) => encode(x, depth + 1)) };
  if (v instanceof Uint8Array || (typeof Buffer !== "undefined" && Buffer.isBuffer(v))) {
    return { [TAG]: "bytes", v: Buffer.from(v).toString("base64") };
  }
  if (v instanceof Set) return { [TAG]: "set", v: [...v].map((x) => encode(x, depth + 1)) };
  if (v instanceof Map) {
    return { [TAG]: "dict", v: [...v.entries()].map(([k, x]) => [encode(k, depth + 1), encode(x, depth + 1)]) };
  }
  if (v instanceof Date) return { [TAG]: "opaque", v: "Date", repr: v.toISOString() };
  if (v instanceof Error) return { [TAG]: "opaque", v: "Error", repr: String(v).slice(0, 200) };
  if (t === "object") {
    // A plain object is the idiomatic translation of a Python dict.
    return {
      [TAG]: "dict",
      v: Object.entries(v).map(([k, x]) => [k, encode(x, depth + 1)]),
    };
  }
  return { [TAG]: "opaque", v: t, repr: String(v).slice(0, 200) };
}

function decode(v, depth = 0) {
  if (v === null || typeof v !== "object") return v;
  const tag = v[TAG];
  if (tag === undefined) return v;
  switch (tag) {
    case "int": {
      const b = BigInt(v.v);
      if (INT_POLICY === "bigint") return b;
      if (INT_POLICY === "number") return Number(b);
      return (b >= -9007199254740991n && b <= 9007199254740991n) ? Number(b) : b;
    }
    case "f64": return bitsToF64(v.v);
    case "bytes": return Uint8Array.from(Buffer.from(v.v, "base64"));
    case "list": return v.v.map((x) => decode(x, depth + 1));
    case "tuple": return v.v.map((x) => decode(x, depth + 1)); // no tuple in JS
    case "set": return new Set(v.v.map((x) => decode(x, depth + 1)));
    case "dict": {
      const out = {};
      for (const [k, x] of v.v) out[typeof k === "string" ? k : String(decode(k, depth + 1))] = decode(x, depth + 1);
      return out;
    }
    case "undef": return undefined;
    default: throw new Error("unknown wire tag: " + tag);
  }
}

function errObj(e, phase) {
  const name = (e && e.constructor && e.constructor.name) || (e && e.name) || "Error";
  const msg = (e && e.message !== undefined) ? String(e.message) : String(e);
  return { ok: false, error: { type: name, message: msg.slice(0, 500), phase } };
}

async function main() {
  const payload = JSON.parse(readFileSync(0, "utf-8"));
  if (payload.int_policy) INT_POLICY = payload.int_policy;
  const results = [];

  // Silence the candidate; stray logging must not reach the transcript.
  const noop = () => {};
  console.log = console.info = console.warn = console.error = console.debug = noop;

  let fn;
  try {
    const mod = await import(pathToFileURL(payload.module_path).href);
    fn = mod[payload.fn] ?? (mod.default && mod.default[payload.fn]);
    if (typeof fn !== "function") throw new Error(`export '${payload.fn}' is not a function`);
  } catch (e) {
    const err = errObj(e, "import");
    writeFileSync(payload.out_path, JSON.stringify(payload.cases.map(() => err)));
    return;
  }

  for (const args of payload.cases) {
    let decoded;
    try {
      decoded = args.map((a) => decode(a));
    } catch (e) {
      results.push(errObj(e, "decode"));
      continue;
    }
    try {
      let value = fn(...decoded);
      if (value && typeof value.then === "function") value = await value;
      results.push({ ok: true, value: encode(value) });
    } catch (e) {
      results.push(errObj(e, "call"));
    }
  }

  writeFileSync(payload.out_path, JSON.stringify(results));
}

main().catch((e) => {
  try {
    const payload = JSON.parse(readFileSync(0, "utf-8"));
    writeFileSync(payload.out_path, JSON.stringify([errObj(e, "harness")]));
  } catch { process.exit(3); }
});
