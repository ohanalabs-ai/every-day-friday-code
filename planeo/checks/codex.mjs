// Real Codex app-server, isolated homes and config/read only. No account or turn.
import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import assert from "node:assert/strict";
import { codexConfig } from "../enterprise.mjs";

for (const config of [
  { provider: "amazon-bedrock", profile: "synthetic", region: "us-west-2" },
  { provider: "amazon-bedrock-runtime", profile: "synthetic", region: "us-west-2" },
  { provider: "gcp", project: "example-project", location: "global" },
  { provider: "azure", resource: "example-resource", az: "/usr/local/bin/az" },
]) {
  config.model = "synthetic-deployment";
  const dir = mkdtempSync(join(tmpdir(), "planeo-codex-"));
  writeFileSync(join(dir, "config.toml"), codexConfig(config), { mode: 0o600 });
  const child = spawn("codex", ["app-server"], {
    cwd: dir,
    env: { HOME: dir, CODEX_HOME: dir, PATH: process.env.PATH },
    stdio: ["pipe", "pipe", "ignore"],
  });
  const timer = setTimeout(() => child.kill(), 15000);
  const send = (id, method, params) => child.stdin.write(JSON.stringify({ id, method, params }) + "\n");
  try {
    let pass = false;
    send(0, "initialize", { clientInfo: { name: "planeo", version: "1" } });
    for await (const line of createInterface({ input: child.stdout })) {
      const response = JSON.parse(line);
      if (response.id === 0) send(1, "config/read", {});
      if (response.id === 1) {
        const read = response.result?.config;
        assert.equal(read?.model_provider, config.provider);
        assert.equal(read.model, config.model);
        pass = true;
        break;
      }
    }
    assert.ok(pass, config.provider + " not confirmed by this version of Codex.");
    console.log("PASS config/read", config.provider);
  } finally {
    clearTimeout(timer);
    if (child.exitCode === null && !child.signalCode) {
      const done = new Promise((resolve) => child.on("exit", resolve));
      child.kill();
      await done;
    }
    rmSync(dir, { recursive: true, force: true });
  }
}
