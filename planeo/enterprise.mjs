import { existsSync, readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { privatePath, readPrivate, requirePilot as check } from "./files.mjs";
import { cloudFor } from "../src/planeo-routes.ts";
import { readClaudeSettings } from "../src/runner/claude-settings.ts";

// Generate a deliberately small native Codex configuration. No arbitrary
// command, endpoint, inline credential or secret interpolation in TOML.
export function codexConfig(c) {
  const field = (s, re = /^[a-zA-Z0-9_.:/-]{1,180}$/) => {
    check(typeof s === "string" && re.test(s) && !s.includes("REPLACE_"), "Fill in all provider fields with valid identifiers.");
    return JSON.stringify(s);
  };
  const provider = c?.provider;
  const head = "model = " + field(c?.model) + "\nmodel_provider = " + field(provider) + "\n";
  const block = "\n[model_providers." + provider;
  const fields = (...keys) =>
    check(
      Object.keys(c).every((k) => ["provider", "model", ...keys].includes(k)),
      "Unknown Codex profile field.",
    );
  if (provider === "amazon-bedrock" || provider === "amazon-bedrock-runtime") {
    fields("profile", "region");
    return (
      head +
      block +
      ".aws]\nprofile = " +
      field(c.profile, /^[\w.@+-]{1,100}$/) +
      "\nregion = " +
      field(c.region, /^[a-z0-9-]{4,40}$/) +
      "\n"
    );
  }
  if (provider === "gcp") {
    fields("project", "location");
    return head + block + "]\nproject_id = " + field(c.project) + "\nlocation = " + field(c.location) + "\n";
  }
  check(provider === "azure", "Unsupported Codex cloud.");
  fields("resource", "az");
  field(c.resource, /^[a-zA-Z0-9][a-zA-Z0-9-]{1,62}$/);
  check(
    typeof c.az === "string" && /^\/[a-zA-Z0-9_./ -]+\/az$/.test(c.az) && !c.az.includes(".."),
    "Set an approved absolute Azure CLI path ending in /az.",
  );
  return (
    head +
    block +
    ']\nname = "Azure OpenAI"\nwire_api = "responses"\nbase_url = "https://' +
    c.resource +
    '.openai.azure.com/openai/v1"\n' +
    block +
    ".auth]\ncommand = " +
    JSON.stringify(c.az) +
    '\nargs = ["account", "get-access-token", "--scope", "https://ai.azure.com/.default", "--query", "accessToken", "-o", "tsv"]\ntimeout_ms = 15000\nrefresh_interval_ms = 300000\n'
  );
}

export async function enterpriseProfile(root, useFile) {
  const config = readPrivate(join(root, "enterprise.json"));
  check(
    config && Object.keys(config).every((k) => ["claudeSettings", "codex", "awsCredentialsFile"].includes(k)),
    "Unknown profile field.",
  );
  const settings = privatePath(config.claudeSettings, false, true);
  const claude = await readClaudeSettings(settings);
  const viewClaude = cloudFor(claude.provider);
  const source = readFileSync(settings, "utf8");
  const { env = {} } = JSON.parse(source);
  const selectors = ["BEDROCK", "FOUNDRY", "VERTEX", "ANTHROPIC_AWS"].filter((k) => /^(1|true|yes|on)$/i.test(env["CLAUDE_CODE_USE_" + k]));
  check(viewClaude && selectors.length === 1 && !source.includes("REPLACE_"), "Choose one real Claude cloud settings file.");
  check(
    !Object.keys(env).some((k) =>
      /^(AWS_(ACCESS_KEY_ID|SECRET_ACCESS_KEY|SESSION_TOKEN|SHARED_CREDENTIALS_FILE)|ANTHROPIC_(API_KEY|AUTH_TOKEN|BASE_URL)|CLAUDE_CODE_OAUTH_TOKEN)$/.test(
        k,
      ),
    ),
    "Keep credentials outside Claude settings. Select the credentials file through the pilot.",
  );
  const c = config.codex,
    toml = codexConfig(c);
  const sessionFile = useFile ? privatePath(config.awsCredentialsFile) : undefined;
  if (useFile) {
    check(viewClaude === "AWS" || cloudFor(c.provider) === "AWS", "No AWS route is selected.");
    if (viewClaude === "AWS")
      check(typeof env.AWS_PROFILE === "string" && env.AWS_PROFILE.length, "Name the AWS_PROFILE in the Claude settings file.");
  }
  const codexHome = join(root, "enterprise", "codex"),
    claudeHome = join(root, "enterprise", "claude");
  for (const home of [codexHome, claudeHome]) {
    mkdirSync(home, { recursive: true, mode: 0o700 });
    privatePath(home, true);
  }
  const path = join(codexHome, "config.toml");
  if (!existsSync(path)) writeFileSync(path, toml, { flag: "wx", mode: 0o600 });
  function verify() {
    check(
      readFileSync(privatePath(path), "utf8") === toml && readFileSync(privatePath(settings, false, true), "utf8") === source,
      "Managed profile changed. Stop the pilot and create a fresh profile before continuing.",
    );
    if (sessionFile) privatePath(sessionFile);
  }
  verify();
  return {
    settings,
    viewClaude,
    sessionFile,
    provider: c.provider,
    model: c.model,
    profile: c.profile,
    region: c.region,
    toml,
    codexHome,
    claudeHome,
    check: verify,
  };
}
