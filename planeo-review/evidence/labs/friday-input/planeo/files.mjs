import { homedir } from "node:os";
import { isAbsolute, join, resolve, sep } from "node:path";
import { readFileSync, lstatSync, realpathSync, renameSync, writeFileSync } from "node:fs";
import { randomUUID } from "node:crypto";

export class PilotError extends Error {
  name = "PilotError";
}
export function requirePilot(ok, reason) {
  if (!ok) throw new PilotError(reason);
}
export function privatePath(path, dir = false, settings = false) {
  requirePilot(typeof path === "string" && path.length < 2048 && !/[\x00-\x1f]/.test(path), "Expected a private path.");
  if (path.startsWith("~/")) path = join(homedir(), path.slice(2));
  requirePilot(isAbsolute(path), "Use an absolute path or ~/.");
  const info = lstatSync(path, { throwIfNoEntry: false });
  requirePilot(
    info &&
      (dir ? info.isDirectory() : info.isFile()) &&
      info.uid === process.getuid() &&
      !(info.mode & (settings ? 0o022 : 0o077)) &&
      (dir || (info.size > 0 && info.size <= 1048576)),
    "Check the private path, owner, size and permissions. Use 0700 for folders and 0600 for files.",
  );
  const real = realpathSync(path),
    repo = realpathSync(resolve("."));
  requirePilot(real !== repo && !real.startsWith(repo + sep), "Keep profiles outside this checkout.");
  return real;
}
export function readPrivate(path) {
  try {
    return JSON.parse(readFileSync(privatePath(path), "utf8"));
  } catch (e) {
    if (e instanceof PilotError) throw e;
    throw new PilotError("Check private JSON syntax.");
  }
}
export function save(path, obj) {
  const tmp = path + "." + randomUUID();
  writeFileSync(tmp, JSON.stringify(obj, null, 2) + "\n", { flag: "wx", mode: 0o600 });
  renameSync(tmp, path);
}
