import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, rmSync, chmodSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";
import { installPilot, assertRoute, routeEnv } from "../src/runner/planeo.js";
import { cloudFor } from "../src/planeo-routes.js";
import { claudeSettings, pickClaudeSettings } from "../src/runner/claude-settings.js";
import { ADAPTERS, loginStatus } from "../src/runner/adapters.js";

const { enterpriseProfile, codexConfig } = await import(pathToFileURL(resolve("planeo/enterprise.mjs")).href);
test("cloud selectors map to badges and reject unapproved providers and inline values", () => {
  for (const [type, cloud] of [
    ["Bedrock", "AWS"],
    ["amazon-bedrock", "AWS"],
    ["amazon-bedrock-runtime", "AWS"],
    ["Vertex", "Google"],
    ["gcp", "Google"],
    ["Foundry", "Azure"],
    ["azure", "Azure"],
  ])
    assert.equal(cloudFor(type), cloud);
  assert.equal(cloudFor("unknown"), undefined);
  assert.throws(() => codexConfig({ provider: "other", model: "probe" }));
  assert.throws(() => codexConfig({ provider: "azure", model: "probe", az: "/opt/bin/az", resource: "wrong.example" }));
  assert.throws(() => codexConfig({ provider: "gcp", model: "probe", location: "global", project: "x", token: "sentinel" }));
});
test("enterprise Main binds CLI options to one private pilot and refuses fallback", { skip: process.platform === "win32" }, async (t) => {
  const root = mkdtempSync(join(tmpdir(), "friday-pilot-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const settings = join(root, "Claude route.json"),
    aws = join(root, "AWS session"),
    file = join(root, "enterprise.json");
  const put = (p: string, j: unknown) => writeFileSync(p, JSON.stringify(j), { mode: 0o600 });
  put(settings, { env: { CLAUDE_CODE_USE_BEDROCK: "1", AWS_PROFILE: "fixture" } });
  put(file, {
    claudeSettings: settings,
    awsCredentialsFile: aws,
    codex: { provider: "amazon-bedrock", model: "synthetic", region: "us-west-2", profile: "fixture" },
  });
  await assert.rejects(enterpriseProfile(root, true));
  writeFileSync(aws, "[fixture]\n", { mode: 0o600 });
  chmodSync(aws, 0o644);
  await assert.rejects(enterpriseProfile(root, true));
  chmodSync(aws, 0o600);
  const profile = await enterpriseProfile(root, true);
  assert.doesNotMatch(readFileSync(join(profile.codexHome, "config.toml"), "utf8"), /AWS session/);
  installPilot({
    enterprise: profile,
    view: () => {
      throw Error();
    },
    select: () => {},
  });
  const env = {
    AWS_SESSION_TOKEN: "fixture",
    AWS_SHARED_CREDENTIALS_FILE: "other",
    OPENAI_API_KEY: "fixture",
    ANTHROPIC_API_KEY: "fixture",
  };
  const child = routeEnv(env, "codex");
  assert.equal(child.CODEX_HOME, profile.codexHome);
  assert.equal(child.AWS_PROFILE, "fixture");
  assert.equal(child.AWS_SHARED_CREDENTIALS_FILE, aws);
  assert.equal(child.OPENAI_API_KEY, undefined);
  assert.equal(child.AWS_SESSION_TOKEN, undefined);
  assert.equal(routeEnv(env, "claude").ANTHROPIC_API_KEY, undefined);
  assert.equal(routeEnv(env, "claude").AWS_SHARED_CREDENTIALS_FILE, aws);
  assert.equal(env.AWS_SHARED_CREDENTIALS_FILE, "other");
  assert.equal((await claudeSettings())?.file, settings);
  assert.equal(await loginStatus("codex", "unused"), null);
  await assert.rejects(pickClaudeSettings(""));
  assert.throws(() => assertRoute("codex", null, true));
  assert.throws(() => routeEnv(env, "codex", "personal"));
  await assert.rejects(claudeSettings("personal"));
  const requests: any[] = [];
  const parse = ADAPTERS.codex.parser(
    { prompt: "scope", mode: "plan", resumeId: null, system: "", model: "synthetic" } as any,
    { cwd: root, write: (s: string) => requests.push(JSON.parse(s)), end: () => {} } as any,
  );
  parse(JSON.stringify({ id: 0, result: {} }));
  const start = requests.find((m) => m.method === "thread/start");
  assert.equal(start.params.modelProvider, "amazon-bedrock");
  assert.equal(start.params.model, "synthetic");
  parse(JSON.stringify({ id: start.id, result: { modelProvider: "openai", model: "synthetic", thread: { id: "test" } } }));
  assert.ok(!requests.some((m) => m.method === "turn/start"));
  put(settings, {});
  assert.throws(() => routeEnv(env, "claude"), /changed/);
});

test("guarded templates support each documented Codex provider", () => {
  for (const provider of ["amazon-bedrock", "amazon-bedrock-runtime", "gcp", "azure"]) {
    const fields =
      provider === "gcp"
        ? { project: "test", location: "global" }
        : provider === "azure"
          ? { resource: "test", az: "/usr/bin/az" }
          : { profile: "test", region: "us-west-2" };
    const text = codexConfig({ provider, model: "test", ...fields });
    assert.ok(text.includes('model_provider = "' + provider + '"'));
    assert.ok(!text.includes("api_key"));
  }
});
