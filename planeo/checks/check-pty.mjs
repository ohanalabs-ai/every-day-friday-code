// Smoke test the PTY library resolved by Friday. No interactive user shell or login.
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { loadPty } = await import(pathToFileURL(resolve("src/runner/terminals.ts")).href);
const spawn = await loadPty(() => {});
if (!spawn) throw Error("No usable PTY. Check the native build and install policy.");
const shell = spawn("/bin/sh", ["-c", "test -t 0 && test -t 1 && printf 'PL%so\\n' ane"], {
  cwd: process.cwd(),
  env: { PATH: "/usr/bin:/bin", HOME: process.env.HOME, TERM: "xterm-256color" },
  cols: 90,
  rows: 24,
});
let text = "";
await new Promise((ok, fail) => {
  const timeout = setTimeout(() => {
    shell.kill();
    fail(Error("PTY test timed out"));
  }, 6000);
  shell.onData((chunk) => {
    text += chunk;
  });
  shell.onExit(({ exitCode }) => {
    clearTimeout(timeout);
    if (exitCode === 0 && text.includes("PLaneo")) ok();
    else fail(Error("Shell started without a working TTY"));
  });
});
console.log("PASS native PTY opened /bin/sh with terminal input and output");
process.exit(0);
