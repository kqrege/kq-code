const fs = require("node:fs");
const readline = require("node:readline");
const { loadPyodide } = require(process.argv[2]);

const source = process.argv[3];
const tests = String.raw`from contextlib import redirect_stderr, redirect_stdout
import io, json, runpy, sys

def invoke(args, text=""):
    saved_stdin, saved_argv = sys.stdin, sys.argv
    out, err = io.StringIO(), io.StringIO()
    status = 0
    sys.stdin = io.TextIOWrapper(io.BytesIO(text.encode("utf-8")), encoding="utf-8")
    sys.argv = ["checklist.py", *args]
    try:
        with redirect_stdout(out), redirect_stderr(err):
            runpy.run_path("/checklist.py", run_name="__main__")
    except SystemExit as exc:
        status = exc.code or 0
    except Exception as exc:
        status = 1
        err.write(type(exc).__name__ + ": " + str(exc))
    finally:
        sys.stdin, sys.argv = saved_stdin, saved_argv
    return status, out.getvalue(), err.getvalue()

def verify():
    bad = []
    code, out, err = invoke([], "- [ ] open\n  + [X] done\n- ordinary\n")
    if (code, out, err) != (0, "total=2 done=1 open=1\n", ""):
        bad.append("stdin and human output")
    markdown = "~~~info~\n- [x] hidden\n~~~\n" + "\x60"*3 + "text\n" + "\x60"*3 + "~\n- [x] hidden\n" + "\x60"*3 + "\n- [ ] visible\n"
    with open("/fixture.md", "w", encoding="utf-8") as file:
        file.write(markdown)
    code, out, err = invoke(["/fixture.md", "--json"])
    try:
        counters = json.loads(out)
    except ValueError:
        counters = None
    if code != 0 or err or counters != {"total": 1, "done": 0, "open": 1} or not out.endswith("\n"):
        bad.append("UTF-8 file, JSON, or fence handling")
    code, out, err = invoke(["/missing.md"])
    if code == 0 or out or not err.strip():
        bad.append("missing file behavior")
    return "FAIL: " + ", ".join(bad) if bad else "PASS: stdin and human output, fenced Markdown file and JSON, and missing file handling."

verify()
`;
let engine;

async function verify() {
  const stat = fs.lstatSync(source);
  if (!stat.isFile() || stat.isSymbolicLink() || stat.size > 65536) {
    throw new Error("Expected a regular checklist.py under 64 KiB.");
  }
  engine ??= await loadPyodide({ jsglobals: Object.create(null) });
  engine.FS.writeFile("/checklist.py", fs.readFileSync(source));
  return engine.runPython(tests);
}

async function serve() {
  for await (const line of readline.createInterface({ input: process.stdin, crlfDelay: Infinity })) {
    const { id, method, params } = JSON.parse(line);
    if (id === undefined) continue;
    let result;
    if (method === "initialize") {
      result = { protocolVersion: "2025-11-25", capabilities: { tools: {} },
                 serverInfo: { name: "checklist-smoke", version: "1.0.0" } };
    } else if (method === "tools/list") {
      result = { tools: [{ name: "verify", description: "Run the provided smoke checks against the current checklist.py without writing host files. No inputs.",
                           inputSchema: { type: "object", properties: {}, additionalProperties: false } }] };
    } else if (method === "tools/call" && params.name === "verify" && !Object.keys(params.arguments ?? {}).length) {
      let text;
      try {
        text = await verify();
      } catch {
        text = "FAIL: checklist.py could not be loaded or run by the verifier.";
      }
      result = { content: [{ type: "text", text }] };
    } else if (method === "ping") {
      result = {};
    } else {
      console.log(JSON.stringify({ jsonrpc: "2.0", id, error: { code: -32601, message: "Unsupported method." } }));
      continue;
    }
    console.log(JSON.stringify({ jsonrpc: "2.0", id, result }));
  }
}

if (process.argv[4] === "--check") {
  verify().then(console.log, error => { console.error(error.message); process.exitCode = 1; });
} else {
  serve().catch(error => { console.error(error.message); process.exitCode = 1; });
}
