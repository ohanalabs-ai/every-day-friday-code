import { assertRoute, enterprise } from "./planeo.js";
import { mkdir, readdir, readFile, stat, writeFile } from "node:fs/promises";
import { homedir } from "node:os";
import path from "node:path";
import { objectShape, updateJson } from "../safe-file.js";
import { DEFAULT_ACCOUNT, toolHome } from "./accounts.js";

/**
 * The settings file a person picked for Claude Code (issue 74): what they give `claude --settings` in a terminal to run it on
 * Bedrock, say, whose sign-in comes from AWS and is no key to paste. Every Claude Code Friday starts as the tool's own sign-in is
 * started with it. An account added in Friday keeps the sign-in it was added for.
 *
 * Claude Code takes one `--settings` only: of two, the last is used and the first is dropped (2.1.356, tried both ways round). So
 * the person's file goes there, where it is, and Friday's own hooks come beside it as a plugin for that process (hooksPlugin):
 * their file is never copied or merged into one of Friday's, since it may hold keys.
 *
 * Only the file's path is kept. The file is read for whether it is good and which provider it names; no value from it is kept,
 * logged, put in an error or sent to the page.
 */

/** What the plugin with Friday's hooks is called: in a person's file, `enabledPlugins` could turn it off by this name. */
const PLUGIN = "friday-hooks";
/** Settings are a page of text. Anything bigger is some other file. */
const MOST = 1024 * 1024;

export interface ClaudeSettings {
  file: string;
  name: string;
  /** Who runs the model, when the file says: "Bedrock". */
  provider?: string;
  /** Paid for by use: a cloud provider, a key, or a helper that hands one out. Never a person's plan. */
  byUse: boolean;
  /** It signs Claude Code in by itself, so this computer's own sign-in, and its plan's limits, aren't what it runs on. */
  signsIn: boolean;
  /** Changes when the file does: a Claude Code already running read the file as it started. */
  tag: string;
}

const store = () => path.join(process.env.FRIDAY_STATE_DIR || path.join(homedir(), ".friday"), "claude-settings.json");
const shape = (v: unknown) => objectShape<{ file?: string }>(v);

/** Claude Code's providers, by the variable that turns each on. */
const PROVIDERS: [on: string, name: string][] = [
  ["CLAUDE_CODE_USE_BEDROCK", "Bedrock"],
  ["CLAUDE_CODE_USE_ANTHROPIC_AWS", "AWS"],
  ["CLAUDE_CODE_USE_VERTEX", "Vertex"],
  ["CLAUDE_CODE_USE_FOUNDRY", "Foundry"],
];

/** A path as a person types it: "~" for their home, on Windows with either slash. */
export const typedPath = (p: string, home = homedir()): string => {
  const t = p.trim().replace(/^"(.*)"$/, "$1");
  return t && path.resolve(t.replace(/^~(?=$|[\\/])/, () => home));
};

/** The file at `file`, read for what Friday needs of it. Throws in plain words, never with anything from inside the file. */
export async function readClaudeSettings(file: string): Promise<ClaudeSettings> {
  const name = path.basename(file);
  const no = (why: string) => new Error(`${name} ${why}`);
  let text: string;
  let tag: string;
  try {
    const s = await stat(file);
    if (!s.isFile()) throw no("isn't a file.");
    if (s.size > MOST) throw no("is too big to be a settings file.");
    tag = `${s.mtimeMs}-${s.size}`;
    text = await readFile(file, "utf8");
  } catch (e) {
    const code = (e as NodeJS.ErrnoException).code;
    if (!code) throw e;
    throw no(code === "ENOENT" || code === "ENOTDIR" ? "isn't there." : "can't be opened.");
  }
  let j: Record<string, unknown> | null = null;
  try {
    const v: unknown = JSON.parse(text);
    if (v && typeof v === "object" && !Array.isArray(v)) j = v as Record<string, unknown>;
  } catch {
    // Said below. Never the parser's own words, which quote the file.
  }
  // Claude Code would say so and run on without it, on another account (2.1.356).
  if (!j) throw no("isn't valid JSON.");
  const env = (j.env && typeof j.env === "object" ? j.env : {}) as Record<string, unknown>;
  const has = (k: string) => env[k] !== undefined && env[k] !== null && String(env[k]).trim() !== "";
  const on = (k: string) => /^(1|true|yes|on)$/i.test(String(env[k] ?? "").trim());
  // Friday's hooks keep a shared folder's files from being written over and ask before the screen is used, so a file that would
  // turn them off isn't started with. Each of these did (2.1.356).
  const plugins = (j.enabledPlugins && typeof j.enabledPlugins === "object" ? j.enabledPlugins : {}) as Record<string, unknown>;
  const off = j.disableAllHooks === true ? "disableAllHooks" : on("CLAUDE_CODE_SIMPLE") ? "CLAUDE_CODE_SIMPLE" : Object.keys(plugins).find((k) => k.split("@")[0] === PLUGIN && plugins[k] === false);
  if (off) throw no(`turns off the checks Friday runs before Claude Code changes a file. Take ${off} out of it.`);
  const provider = PROVIDERS.find(([k]) => on(k))?.[1];
  const key = has("ANTHROPIC_API_KEY") || has("ANTHROPIC_AUTH_TOKEN") || !!j.apiKeyHelper;
  return { file, name, ...(provider ? { provider } : {}), byUse: !!provider || key, signsIn: !!provider || key || has("CLAUDE_CODE_OAUTH_TOKEN") || has("ANTHROPIC_BASE_URL"), tag };
}

/** The path picked, or null for none. One that can't be read throws: started without its file, Claude Code could run on another account. */
async function pickedPath(): Promise<string | null> {
  const text = await readFile(store(), "utf8").catch((e: NodeJS.ErrnoException) => {
    if (e.code === "ENOENT") return "{}";
    throw e;
  });
  const file = shape(JSON.parse(text))?.file;
  return typeof file === "string" && file ? file : null;
}

/** The file picked, as it is now, for a Claude Code run as `account`. Null: none picked, or an added account. Throws when it can't be used. */
export async function claudeSettings(account?: string | null): Promise<ClaudeSettings | null> {
  assertRoute("claude", account);
  const active = enterprise();
  if (active) return readClaudeSettings(active.settings);
  if (account && account !== DEFAULT_ACCOUNT) return null;
  try {
    const file = await pickedPath();
    return file ? await readClaudeSettings(file) : null;
  } catch (e) {
    const why = e instanceof SyntaxError ? "Friday couldn't read which one was picked." : (e as Error).message;
    throw new Error(`Claude Code can't start with the settings file picked for it: ${why} Fix it, or change it in Settings › Coding tools.`);
  }
}

/** Picked by the person, or back to none (""). One that can't be used isn't kept. */
export async function pickClaudeSettings(typed: string): Promise<void> {
  if (enterprise()) throw Error("Change the private profile and restart this enterprise pilot.");
  const file = typedPath(typed);
  if (file) await readClaudeSettings(file);
  await updateJson(store(), { shape, empty: (): { file?: string } => ({}), mode: 0o600 }, (cur) => {
    if (file) cur.file = file;
    else delete cur.file;
  });
}

/** What the page is shown: where it is, what it runs on and what is wrong with it, and the files in Claude Code's own profiles folder. */
export async function claudeSettingsView(): Promise<{ file: string | null; name?: string; provider?: string; error?: string; profiles: { name: string; path: string }[] }> {
  if (enterprise()) return {file: null, profiles: [], provider: enterprise()!.viewClaude};
  const dir = path.join(toolHome("claude"), "profiles");
  const names = await readdir(dir).catch(() => [] as string[]);
  const profiles = names.filter((n) => /\.json$/i.test(n) && !n.startsWith(".")).sort().slice(0, 50).map((n) => ({ name: n, path: path.join(dir, n) }));
  // Unreadable: the start says so; here it can be picked again.
  const file = await pickedPath().catch(() => null);
  if (!file) return { file: null, profiles };
  const was = { file, name: path.basename(file), profiles };
  return readClaudeSettings(file).then((s) => ({ ...was, ...(s.provider ? { provider: s.provider } : {}) }), (e: Error) => ({ ...was, error: e.message }));
}

/** Friday's hooks as a plugin of their own in `dir`, for `--plugin-dir`: they run beside the person's (2.1.356, http and command ones). */
export async function hooksPlugin(dir: string, hooks: Record<string, unknown>): Promise<string> {
  await mkdir(path.join(dir, ".claude-plugin"), { recursive: true, mode: 0o700 });
  await mkdir(path.join(dir, "hooks"), { recursive: true, mode: 0o700 });
  // The hooks hold this lane's address and key.
  await writeFile(path.join(dir, "hooks", "hooks.json"), JSON.stringify({ hooks }), { mode: 0o600 });
  await writeFile(path.join(dir, ".claude-plugin", "plugin.json"), JSON.stringify({ name: PLUGIN, version: "1.0.0", description: "Friday's hooks for this thread" }), { mode: 0o600 });
  return dir;
}
