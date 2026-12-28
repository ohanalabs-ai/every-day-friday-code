// Only accepts digests and public labels. The input is never code or an executable path.
import {generateKeyPairSync} from "node:crypto";
import {writeFileSync} from "node:fs";
import {createRequire} from "node:module";
import {join} from "node:path";
import {createInterface} from "node:readline";
import {pathToFileURL} from "node:url";

process.umask(0o077);
const [deps, output, scratch, exercise] = process.argv.slice(2);
const resolve = createRequire(join(deps, "node/package.json")).resolve;
const {createSdkIssuer, receiptIdOf, PolicyDeniedError} =
  await import(pathToFileURL(resolve("@agent-custody/receipts/sdk")));
const keyFile = join(scratch, "signer.key");
const pair = generateKeyPairSync("ed25519");
writeFileSync(keyFile, pair.privateKey.export({format: "pem", type: "pkcs8"}), {flag: "wx", mode: 0o600});
const identity = {keyFile};
const config = {
  identity, receiptsDir: join(output, "receipts"), logFile: join(output, "log.jsonl"),
  framework: "planeo-local-lab",
};
const emit = (value) => process.stdout.write(JSON.stringify(value) + "\n");
emit({public_key: pair.publicKey.export({format: "pem", type: "spki"})});

if (exercise === "policy") {
  // Actual Cedar gate around a local deterministic function. No external side effects.
  const policyFile = join(scratch, "policy.cedar");
  writeFileSync(policyFile, 'permit(principal, action == Action::"demo.read", resource);\n');
  const issuer = createSdkIssuer({...config, agentId: "demo", policyFile});
  let calls = 0;
  const work = async () => ({calls: ++calls});
  const result = await issuer.wrap("demo.read", work)({});
  let denied = false;
  try {
    await issuer.wrap("demo.write", work)({});
  } catch (err) {
    if (!(err instanceof PolicyDeniedError)) throw err;
    denied = true;
  }
  emit({calls, result, denied});
} else {
  for await (const line of createInterface({input: process.stdin})) {
    const event = JSON.parse(line);
    const issuer = createSdkIssuer({...config, agentId: event.actor});
    const request = {
      tool: event.tool, args: event,
      session: {id: event.run, toolUseId: event.id},
    };
    const outcome = event.status === "denied"
      ? {status: "denied", reason: "reported denial, see committed output"}
      : event.status === "error"
        ? {status: "error", error: "reported error, see committed output"}
        : {status: event.status, result: {sha256: event.output_sha256}};
    const bundle = await issuer.record(request, outcome);
    emit({receipt: receiptIdOf(bundle)});
  }
}
