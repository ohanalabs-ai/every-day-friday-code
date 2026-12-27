import { existsSync, mkdirSync, readFileSync, realpathSync } from "node:fs";
import { join, resolve, isAbsolute, dirname, sep } from "node:path";
import { spawnSync } from "node:child_process";
import { installPilot } from "../src/runner/planeo.ts";
import { cloudFor } from "../src/planeo-routes.ts";
import { privatePath, readPrivate, requirePilot as check, save, PilotError } from "./files.mjs";
import { enterpriseProfile } from "./enterprise.mjs";
import { loadRoster } from "./roster.mjs";
import { publicRoster, gateways, bridge } from "./remote/a2a.mjs";
import { stub } from "./remote/stub.mjs";

process.umask(0o077);
const [action, directory, choice] = process.argv.slice(2);
const local = { mode: "local", useSessionFile: false };
const valid = (x) =>
  x && ["local", "enterprise"].includes(x.mode) && typeof x.useSessionFile === "boolean" && !(x.mode === "local" && x.useSessionFile);
function pilot(active, options, saveNext) {
  const { preview, enterprise, claude, codex, sessionFileAvailable } = options;
  let current = active,
    next = active;
  installPilot({
    enterprise,
    view: () => ({ preview, active: current, next, sessionFileAvailable, ...(current.mode === "enterprise" ? { claude, codex } : {}) }),
    select: (data) => {
      check(valid(data) && (!data.useSessionFile || sessionFileAvailable), "Invalid mode or unregistered session file.");
      const picked = { mode: data.mode, useSessionFile: data.useSessionFile };
      saveNext?.(picked);
      next = picked;
      if (preview) current = next;
    },
  });
}
async function launch() {
  loadRoster();
  if (action === "preview" || action === "remote") {
    if (action === "remote") {
      const fixture = directory === "stub" ? await stub() : undefined;
      const call = bridge(fixture?.routes ?? gateways(directory));
      installPilot({
        view: () => ({ preview: true, stub: !!fixture, remote: publicRoster, active: local, next: local, sessionFileAvailable: false }),
        select: () => {
          throw new PilotError("Remote execution is a separate pilot.");
        },
        call,
      });
      console.log(
        fixture ? "Local A2A protocol fixture." : "Live gateway. Only the A2A panel sends messages. Normal model charges may apply.",
      );
    } else {
      check(!directory || ["AWS", "Google", "Azure"].includes(directory), "Choose AWS, Google or Azure.");
      pilot(directory ? { ...local, mode: "enterprise" } : local, {
        preview: true,
        claude: directory || "AWS",
        codex: directory || "Azure",
        sessionFileAvailable: true,
      });
      console.log("Simulated agents. Human terminals are real local shells.");
    }
    process.argv.push("--view");
    await import("./checks/seed.mjs");
    return;
  }
  check(directory && isAbsolute(directory), "Supply an absolute pilot directory outside this checkout.");
  if (action === "init") {
    const parent = realpathSync(dirname(resolve(directory)));
    check(
      !existsSync(directory) && !(parent + sep).startsWith(realpathSync(resolve(".")) + sep),
      "Choose a new private folder outside the checkout.",
    );
    mkdirSync(directory, { mode: 0o700 });
    save(join(directory, "next.json"), local);
    save(join(directory, "enterprise.json"), JSON.parse(readFileSync(new URL("./templates/aws-enterprise.json", import.meta.url), "utf8")));
    console.log("Created private local pilot. Edit enterprise.json before enabling enterprise.");
    return;
  }
  const root = privatePath(directory, true),
    configFile = join(root, "enterprise.json"),
    nextFile = join(root, "next.json");
  const config = readPrivate(configFile);
  if (action === "choose-file") {
    config.awsCredentialsFile = choice === "none" ? null : privatePath(choice);
    save(configFile, config);
    const next = readPrivate(nextFile);
    if (next.mode === "enterprise") save(nextFile, { mode: "enterprise", useSessionFile: !!config.awsCredentialsFile });
    console.log("Updated private AWS credentials-file reference. Restart to use it.");
    return;
  }
  const active =
    action === "validate" || choice
      ? { mode: action === "validate" ? "enterprise" : choice, useSessionFile: choice !== "local" && !!config.awsCredentialsFile }
      : readPrivate(nextFile);
  check(valid(active), "Invalid mode. Choose local or enterprise.");
  const data = join(root, active.mode);
  const enterprise = active.mode === "enterprise" ? await enterpriseProfile(root, active.useSessionFile) : undefined;
  if (action === "validate") {
    console.log(
      "Private files accepted. Claude via",
      enterprise.viewClaude,
      "· Codex via",
      cloudFor(enterprise.provider),
      ". Authentication unverified.",
    );
    return;
  }
  check(action === "start", "Unknown pilot command.");
  const base = join(data, "workspace");
  mkdirSync(data, { mode: 0o700, recursive: true });
  privatePath(data, true);
  if (!existsSync(base)) {
    console.log("Seeding and verifying both crews before live startup.");
    const r = spawnSync(process.execPath, ["--import", "tsx", "planeo/checks/seed.mjs"], {
      stdio: "inherit",
      env: {
        HOME: data,
        PATH: process.env.PATH,
        PLANEO_PREPARE: base,
        FRIDAY_NO_TOOL_UPDATES: "1",
        FRIDAY_NO_PTY_INSTALL: "1",
        FRIDAY_NO_TELEMETRY: "1",
      },
    });
    check(r.status === 0, "Seed failed. Review the log and use a fresh pilot.");
  }
  privatePath(base, true);
  check(readFileSync(join(base, "planeo-friday-version"), "utf8").trim() === "planeo-pilot-v1", "Pilot setup incomplete.");
  process.env.FRIDAY_HOME = join(base, "friday-data");
  process.env.FRIDAY_STATE_DIR = join(base, "runner");
  if (enterprise) {
    process.env.CODEX_HOME = enterprise.codexHome;
    process.env.CLAUDE_CONFIG_DIR = enterprise.claudeHome;
  }
  pilot(
    active,
    {
      preview: false,
      enterprise,
      claude: enterprise?.viewClaude,
      codex: cloudFor(enterprise?.provider),
      sessionFileAvailable: !!config.awsCredentialsFile,
    },
    (x) => save(nextFile, x),
  );
  if (choice) save(nextFile, active);
  console.log("LIVE •", active.mode, "• Real tools, real billing. Keep the one-time link private.");
  process.argv = [process.execPath, "bin/friday.mjs", "--no-open"];
  await import("../src/local/main.ts");
}
launch().catch((e) => {
  console.error(
    e instanceof PilotError
      ? e.message
      : "Launch failed. Verify dependencies, private files, pilot state and permissions. Stop other copies first.",
  );
  process.exit(1);
});
