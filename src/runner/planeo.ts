import type { RouteView } from "../planeo-routes.js";

// Installed only by the explicit Planeo launcher. A mode change applies at the
// next startup. No already-running child or shared transcript changes providers.
export interface Enterprise {
  settings: string;
  viewClaude: string;
  provider: string;
  model: string;
  toml: string;
  codexHome: string;
  claudeHome: string;
  sessionFile?: string;
  profile?: string;
  region?: string;
  check: () => void;
}
export interface Pilot {
  view: () => RouteView;
  select: (data: unknown) => void;
  call?: (data: unknown) => Promise<unknown>;
  enterprise?: Enterprise;
}
let current: Pilot | undefined;
export const pilot = () => current;
export function installPilot(value: Pilot) {
  if (current) throw Error("Restart before changing pilots.");
  current = value;
}
export const enterprise = () => current?.enterprise;
export function assertRoute(tool?: string, account?: string | null, sandbox = false) {
  if (!enterprise() || (tool !== "codex" && tool !== "claude")) return;
  if (sandbox || (account && account !== "default"))
    throw Error("Enterprise pilots require local Main. Use a separate local pilot for added accounts or sandboxes.");
  enterprise()!.check();
}

// Applied after folder settings. Only these harness children receive the
// optional credentials-file reference. The SDK handles its contents and expiry.
export function routeEnv(env: NodeJS.ProcessEnv, tool?: string, account?: string | null) {
  const p = enterprise();
  if (!p || (tool !== "codex" && tool !== "claude")) return env;
  assertRoute(tool, account);
  const out = { ...env };
  for (const key of Object.keys(out)) {
    if (
      /^(AWS_|ANTHROPIC_|CLAUDE_CODE_USE_|CLAUDE_CODE_OAUTH_TOKEN|OPENAI_|CODEX_API_KEY|GOOGLE_APPLICATION_CREDENTIALS|GOOGLE_CLOUD_|AZURE_OPENAI_)/.test(
        key,
      )
    )
      delete out[key];
  }
  if (tool === "codex") {
    out.CODEX_HOME = p.codexHome;
    if (p.profile) out.AWS_PROFILE = p.profile;
    if (p.region) out.AWS_REGION = p.region;
  } else {
    out.CLAUDE_CONFIG_DIR = p.claudeHome;
  }
  if (p.sessionFile && (tool === "claude" ? p.viewClaude === "AWS" : p.provider.startsWith("amazon-bedrock")))
    out.AWS_SHARED_CREDENTIALS_FILE = p.sessionFile;
  return out;
}
