// Disposable lab. Docker uses the operator's normal client configuration. Friday gets a separate temporary home.
import { spawn, spawnSync } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { randomBytes } from "node:crypto";
import { setTimeout as wait } from "node:timers/promises";
import { localDatabase, installReader, graphFor } from "../../src/cockpit/graph.ts";

process.umask(0o077);
const captureFd = Number(process.env.PLANEO_CAPTURE_FD);
const home = mkdtempSync(join(tmpdir(), "planeo-cockpit-"));
const dockerEnv = { ...process.env };
const name = "planeo-graph-" + randomBytes(6).toString("hex");
const docker = (...args) => spawnSync("docker", args, { env: dockerEnv, encoding: "utf8", timeout: 15000 });
const image = "neo4j:5.26-community@sha256:1d8d184679210c332c1ce719bc6b4d17dbed03ee80c419d0c10296fe6ecf3fd5";
let child,
  friday,
  stopping = false;
async function close(code) {
  if (stopping) return;
  stopping = true;
  try {
    await friday?.close();
  } finally {
    if (child && child.exitCode === null) docker("stop", "-t", "4", name);
    rmSync(home, { recursive: true, force: true });
    process.exit(code);
  }
}
for (const s of ["SIGINT", "SIGTERM"]) process.once(s, () => void close(0));
async function graph() {
  const endpoint = dockerEnv.DOCKER_HOST || docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}").stdout?.trim();
  if (!endpoint?.startsWith("unix://") || (dockerEnv.DOCKER_CONTEXT && dockerEnv.DOCKER_HOST))
    throw Error("Use a local Docker socket on macOS or Linux for the Neo4j lab.");
  console.log("Starting ephemeral Neo4j 5.26 on loopback…");
  const password = randomBytes(24).toString("hex");
  // Never include a password in argv or Docker's saved container configuration.
  child = spawn(
    "docker",
    [
      "run",
      "--rm",
      "-i",
      "--name",
      name,
      "-p",
      "127.0.0.1::7474",
      "-e",
      "NEO4J_server_memory_heap_initial__size=256m",
      "-e",
      "NEO4J_server_memory_heap_max__size=512m",
      "-e",
      "NEO4J_server_memory_pagecache_size=128m",
      "--entrypoint",
      "tini",
      image,
      "-g",
      "--",
      "/bin/bash",
      "-ec",
      "read -r NEO4J_AUTH; export NEO4J_AUTH; exec /startup/docker-entrypoint.sh neo4j",
    ],
    { env: dockerEnv, stdio: ["pipe", "ignore", "inherit"] },
  );
  child.on("error", () => void close(1));
  child.stdin.on("error", () => {});
  child.stdin.end("neo4j/" + password + "\n");
  for (let i = 0; i < 240; i++) {
    await wait(1000);
    if (child.exitCode !== null) throw Error("Neo4j stopped. Check the local Docker engine.");
    const port = Number(docker("port", name, "7474/tcp").stdout?.match(/^127\.0\.0\.1:(\d+)/)?.[1]);
    if (!port) continue;
    const db = localDatabase(port, password);
    try {
      await db.read("vote");
    } catch {
      continue;
    }
    installReader(db.read);
    for (const crew of ["vote", "shop"]) {
      await db.seed(crew);
      const g = await graphFor(crew);
      console.log("Neo4j verified", crew, g.rows.length, "edges");
    }
    return;
  }
  throw Error("Timed out starting local Neo4j.");
}
try {
  if (process.argv.includes("--neo4j")) await graph();
  if (process.argv.includes("--verify-graph")) {
    if (!child) throw Error("Pass --neo4j");
    await close(0);
  }
  // No user harness profiles or API keys in the Friday lab.
  const path = process.env.PATH;
  for (const key of Object.keys(process.env)) delete process.env[key];
  Object.assign(process.env, {
    PATH: path,
    HOME: home,
    USERPROFILE: home,
    FRIDAY_HOME: join(home, "friday"),
    FRIDAY_STATE_DIR: join(home, "runner"),
    FRIDAY_TEAMMATES_DRY: "1",
    FRIDAY_NO_TELEMETRY: "1",
    FRIDAY_NO_TOOL_UPDATES: "1",
    FRIDAY_NO_PTY_INSTALL: "1",
    FRIDAY_RELAY: "off",
    FRIDAY_BUILTIN_TAILNET: "0",
  });
  const { startLocal } = await import("../../src/local/start.ts");
  const { enterLink } = await import("../../src/local/local-key.ts");
  friday = await startLocal({ port: 0 });
  if (!friday.key) throw Error("Local entry unavailable.");
  const url = enterLink(friday.url, friday.key, 600000).replace("/#k=", "/?view=planeo#k=");
  console.log("Open this one-time link privately. Ctrl+C stops the lab.");
  // Test automation reads a separate pipe. Never print the key to log files.
  if (process.argv.includes("--capture")) (await import("node:fs")).writeSync(captureFd, url + "\n");
  else if (process.stdout.isTTY) console.log(url);
  else throw Error("Run in an interactive terminal.");
} catch (e) {
  console.error(e.message);
  await close(1);
}
