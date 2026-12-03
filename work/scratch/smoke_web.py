"""One AGT-EN-F Web Call for smoke S-01..S-03. Key stays on this process.

    python smoke_web.py

Serves http://127.0.0.1:8765/ . The page mints a Bolna session, replaces the
microphone with three spoken lines, and logs events to smoke_run.log.
"""
from __future__ import annotations

import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import bolna_api

HERE = Path(__file__).parent
WAV = HERE / "smoke_wav"
LOG = HERE / "smoke_run.log"
HOST, PORT = "127.0.0.1", 8765
LINES = [
    ("s01.wav", "Hello?"),
    ("s02.wav", "Yes, this is Rajesh."),
    ("s03.wav", "It's agricultural land."),
]

PAGE = """<!doctype html>
<meta charset="utf-8">
<title>AGT-EN-F smoke</title>
<button id="go">Start smoke call</button>
<pre id="log"></pre>
<audio id="agent" autoplay></audio>
<script>
const logEl = document.getElementById("log");
function say(m) {
  logEl.textContent += m + "\\n";
  fetch("/log", {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({m})});
}
const ctx = new AudioContext();
const bus = ctx.createGain();
navigator.mediaDevices.getUserMedia = async () => {
  const fork = ctx.createMediaStreamDestination();
  bus.connect(fork);
  const t = fork.stream.getAudioTracks()[0];
  say("gum " + (t ? t.readyState : "none"));
  return fork.stream;
};
</script>
<script src="https://cdn.jsdelivr.net/gh/bolna-ai/web-call@v3.0.1/dist/bolna-web-call.min.js"></script>
<script>
const audio = document.getElementById("agent");
const srcNode = ctx.createMediaElementSource(audio);
const an = ctx.createAnalyser();
an.fftSize = 2048;
srcNode.connect(an);
an.connect(ctx.destination);
function rms() {
  const d = new Uint8Array(an.fftSize);
  an.getByteTimeDomainData(d);
  let s = 0;
  for (const v of d) { const x = (v - 128) / 128; s += x * x; }
  return Math.sqrt(s / d.length);
}
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }
async function waitAgent(ms) {
  const t0 = Date.now();
  let heard = false, quiet = null;
  while (Date.now() - t0 < ms) {
    if (rms() > 0.02) { heard = true; quiet = null; }
    else if (heard) {
      quiet = quiet || Date.now();
      if (Date.now() - quiet > 1700) return "spoke";
    }
    await sleep(120);
  }
  return heard ? "cutoff" : "silent";
}
async function play(name) {
  say("user " + name);
  const buf = await ctx.decodeAudioData(await (await fetch("/wav/" + name)).arrayBuffer());
  const src = ctx.createBufferSource();
  src.buffer = buf;
  src.connect(bus);
  src.start();
  await new Promise(r => { src.onended = r; });
  await sleep(400);
}
document.getElementById("go").onclick = async () => {
  try {
    await ctx.resume();
    const Ctor = window.BolnaWebCall.BolnaWebCall || window.BolnaWebCall;
    const call = new Ctor({ sessionUrl: "/api/bolna-session", audioElement: audio });
    call.on("state-change", s => say("state " + s));
    call.on("error", e => say("error " + (e.code || "") + " " + (e.message || e)));
    call.on("call-end", x => say("call-end " + JSON.stringify(x || {})));
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    gain.gain.value = 0.04;
    osc.connect(gain); gain.connect(bus);
    osc.start();
    await sleep(250);
    say("starting");
    await call.start();
    osc.stop();
    say("connected");
    await sleep(2500);
    await play("s01.wav");
    await sleep(7000);
    await play("s02.wav");
    await sleep(12000);
    await play("s03.wav");
    await sleep(15000);
    try { await call.stop(); } catch (e) { say("stop " + e); }
    say("done");
  } catch (e) {
    say("fail " + (e && e.message ? e.message : e));
  }
};
</script>
"""


def synth() -> None:
    WAV.mkdir(exist_ok=True)
    for name, text in LINES:
        dest = str(WAV / name).replace("'", "''")
        spoken = text.replace("'", "''")
        ps = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$s.SetOutputToWaveFile('{dest}'); "
            f"$s.Speak('{spoken}'); $s.Dispose()"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
        if (WAV / name).stat().st_size < 1000:
            raise SystemExit(f"wav too small: {name}")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._send(200, PAGE)
            return
        if path.startswith("/wav/"):
            p = WAV / path.split("/")[-1]
            if p.is_file():
                self._send(200, p.read_bytes(), "audio/wav")
                return
        self._send(404, "no")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(n).decode("utf-8") if n else "{}"
        if self.path == "/log":
            msg = json.loads(raw).get("m", "")
            with LOG.open("a", encoding="utf-8") as f:
                f.write(msg + "\n")
            print(msg, flush=True)
            self._send(200, "ok", "text/plain")
            return
        if self.path == "/api/bolna-session":
            aid = bolna_api.load_ids()["agents"]["AGT-EN-F"]
            try:
                session = bolna_api.api("POST", "/web-call/session", {"agent_id": aid})
            except SystemExit as e:
                self._send(502, json.dumps({"error": str(e)}), "application/json")
                return
            self._send(200, json.dumps(session), "application/json")
            return
        self._send(404, "no")


def main() -> int:
    synth()
    LOG.write_text("", encoding="utf-8")
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"smoke page http://{HOST}:{PORT}/", flush=True)
    httpd.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
