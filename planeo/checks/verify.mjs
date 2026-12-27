// Run from the pinned Friday checkout via profiles.sh. Synthetic data only.
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, statSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import assert from "node:assert/strict";
const root = mkdtempSync(join(tmpdir(), "planeo-profiles-"));
const state = join(root, "runner"),
  claude = join(root, "claude"),
  codex = join(root, "codex");
Object.assign(process.env, { HOME: root, CLAUDE_CONFIG_DIR: claude, CODEX_HOME: codex, FRIDAY_STATE_DIR: state, FRIDAY_NO_TELEMETRY: "1" });
const src = (mod) => import(pathToFileURL(resolve("src/runner", mod + ".ts")).href);
const { claudeSettings, claudeSettingsView, pickClaudeSettings, hooksPlugin } = await src("claude-settings");
const { accountEnv, addAccount, toolHome } = await src("accounts");
const { ADAPTERS } = await src("adapters");
const profiles = join(claude, "profiles");
const write = (file, o) => writeFileSync(file, JSON.stringify(o), { mode: 0o600 });
const box = join(root, "approved location");
mkdirSync(box);
mkdirSync(profiles, { recursive: true });
const bed = join(profiles, "bedrock.json"),
  alt = join(box, "foundry.json");
try {
  write(bed, { env: { CLAUDE_CODE_USE_BEDROCK: "1", AWS_PROFILE: "fixture-only" } });
  write(join(profiles, "anthropic.jsons"), {});
  write(alt, { env: { CLAUDE_CODE_USE_FOUNDRY: "1", ANTHROPIC_FOUNDRY_RESOURCE: "example" } });
  await pickClaudeSettings(bed);
  const saved = join(state, "claude-settings.json");
  assert.deepEqual(JSON.parse(readFileSync(saved, "utf8")), { file: bed });
  assert.equal(statSync(saved).mode & 0o777, 0o600);
  assert.deepEqual(
    (await claudeSettingsView()).profiles.map((x) => x.name),
    ["bedrock.json"],
  );
  assert.equal((await claudeSettings()).provider, "Bedrock");
  console.log("PASS Main reads Bedrock, non-JSON suffixes are skipped, pointer contains only the absolute path at mode 0600");
  const own = (await addAccount("claude", "Anthropic Personal")).id;
  assert.equal(await claudeSettings(own), null);
  assert.equal((await claudeSettings("default")).file, bed);
  assert.ok(accountEnv("claude", own).CLAUDE_CONFIG_DIR !== claude);
  const first = await addAccount("codex", "Second ChatGPT");
  assert.equal(toolHome("codex"), codex);
  assert.ok(accountEnv("codex", first.id).CODEX_HOME !== codex);
  console.log("PASS added Claude account skips Main settings, added Codex account has a distinct login home");
  const plugin = await hooksPlugin(join(root, "hook-plugin"), { PreToolUse: [] });
  const args = ADAPTERS.claude.args({
    mode: "plan",
    settings: "unused-hook-file",
    ownSettings: { file: bed, plugin },
    prompt: "test",
    cwd: root,
  });
  assert.equal(args.filter((x) => x === "--settings").length, 1);
  assert.equal(args[args.indexOf("--settings") + 1], bed);
  assert.equal(args[args.indexOf("--plugin-dir") + 1], plugin);
  assert.ok(!args.includes("unused-hook-file"));
  console.log("PASS native adapter builds one --settings and includes the Friday hook plugin");
  await pickClaudeSettings(alt);
  assert.equal((await claudeSettings()).provider, "Foundry");
  assert.equal(await claudeSettings(own), null);
  const bad = join(root, "blocked.json");
  write(bad, { disableAllHooks: true });
  await assert.rejects(() => pickClaudeSettings(bad));
  assert.equal((await claudeSettings()).file, alt);
  writeFileSync(alt, "{ broken");
  await assert.rejects(() => claudeSettings());
  await pickClaudeSettings("");
  assert.equal(await claudeSettings(), null);
  console.log("PASS arbitrary path with spaces, Foundry detection, invalid file refusal, guard protection and None reset");
  console.log("No real credential, provider request or CLI login used.");
} finally {
  rmSync(root, { recursive: true, force: true });
}
