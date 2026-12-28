# Connecting personal and enterprise accounts on a Mac

For the [patched terminal pilot](fork/README.md), substitute `terminal.sh` for `profiles.sh` in this guide. Run each live launch in an interactive terminal.

## The answer to Friday issue #74

[Issue #74](https://github.com/splashxmoon/friday-code/issues/74) was open with zero comments when checked. The latest release returned by GitHub was **v0.4.24**. That version has multiple logins but lacks the file picker. The newer [source snapshot labeled 0.4.25](https://github.com/splashxmoon/friday-code/tree/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc) implements the request by name. Check the feature in your installed build. The source launcher in this kit fixes the revision to that commit. Its presence in source does not establish which build is on your Mac.

| Desired route | Choose | Proof you still need |
|---|---|---|
| Claude Code through AWS Bedrock | Claude **Main**, with the existing Bedrock settings file | Correct AWS principal, region and Bedrock inference event |
| Claude Code on a personal subscription | An **added** Claude login, signed in via browser, or **Main → None** on a clean personal runner | Personal account active, no inherited cloud provider |
| Two distinct Claude JSON files active simultaneously | Two Friday processes with separate runner state. Give each **Main** its own path | Check each runner and correlate a separate request on each side |
| Two ChatGPT subscriptions | Codex **Main** and an added Codex account, both using ChatGPT login | Correct identity on two fresh threads |
| Claude models in Microsoft Foundry | Claude **Main** with the Foundry JSON and an authorized Entra identity | Resource, deployment and invocation in Foundry |
| OpenAI models hosted on Azure | Codex CLI with its own `CODEX_HOME/config.toml` and an Azure deployment | Prove CLI first. Friday’s Codex login check can reject a working custom provider |

### Start with your existing Bedrock file

1. In the terminal where it works, run `command -v claude` and `claude --version`. Run `claude --settings "$HOME/.claude/profiles/bedrock.json"` and inspect `/status`. Use your existing AWS credential process or SSO. If your organization uses IAM Identity Center, renew with `aws sso login --profile NAME`, then verify locally with `aws sts get-caller-identity --profile NAME`. STS alone does not prove model access. Do not send the output, tokens or JSON to anyone.
2. Open **Settings → Coding tools → On this computer → Claude Code settings file**. Friday shows this row when it sees the Claude executable. The picker lists up to 50 nonhidden `.json` names from `$CLAUDE_CONFIG_DIR/profiles` or `~/.claude/profiles`. The chat listing says `anthropic.jsons` while the GitHub issue says `anthropic.json`. Check the real name. The former will not auto-list. A personal subscription normally needs no settings file.
3. Choose **bedrock.json**. For an arbitrary non-repository location use **Choose a file… → Use this file** and enter the absolute path on the computer that runs Claude. The browser variant supports a typed path. Your existing path is `$HOME/.claude/profiles/bedrock.json`. Do not paste AWS session tokens into Friday’s Your keys. Keep dynamic renewal in AWS or the approved helper.
4. In Claude Code accounts, leave **Main** for Bedrock. Add an account called **Anthropic Personal** and sign in through the browser. Pick it explicitly on the relevant teammate or new thread. Use **Use for new sessions** to set a preference. A preference is not enforcement. Open fresh sessions for each test.
5. Please check that the intended agent is actually using the expected account. The picker is ignored for added logins. The default account’s selected file is read again on launch. Friday supplies its own hooks through a plugin. A second wrapper that injects another `--settings` argument can displace one of the files. Selecting **None** removes the Friday override. It does not clear shell variables, user settings, managed settings, project settings or other provider credentials.

**If the menu is missing** — search Settings for “Bedrock”. Check the build and Claude binary path. A Finder-launched app can have a different PATH, AWS environment or keychain context from Warp. Try the source launcher below from the same authorized shell that already works. Friday’s Docker sandbox explicitly rejects a selected host file. Use an approved local test machine, or provision credentials within a supported sandbox design.

**If both accounts use Bedrock** — look for provider settings in the parent shell, shared user settings, managed settings or the project. Do not print values to a log. Move an optional provider selection into the dedicated file if permitted. Leave managed policy intact. Review account and tool failover. If separation is mandatory, use isolated OS users or dedicated machines. Friday can share settings, skills, plugins and transcripts across added accounts.

### Preconfigure with files on the new build

Requires Git, Bash, Node 22+ and npm. Run from the extracted `planeo-friday` directory. Review the installer and the upstream revision before installation. It caches source under `~/.cache/planeo-trials`. Install uses the npm lockfile and disables package lifecycle scripts.

```bash
bash profiles.sh --install
bash profiles.sh --check
# Empty, separate Friday data for checking a single account first
bash profiles.sh --empty "$HOME/planeo-aws" "$HOME/.claude/profiles/bedrock.json"
bash profiles.sh --status "$HOME/planeo-aws"
bash profiles.sh --live "$HOME/planeo-aws"
```

Use the private browser URL printed on your Mac. Ctrl+C closes the server. Restart with **--live** against the same directory. The setup commands refuse existing destinations. For a second process choose another path. Friday picks a free local port. Keep each window clearly labeled and avoid opening the same CLI session in both.

```bash
# A separate pilot using the personal CLI defaults
bash profiles.sh --empty "$HOME/planeo-personal" none
bash profiles.sh --live "$HOME/planeo-personal"
# For two file-backed profiles, replace none above with the second absolute settings path.
```

`--empty` creates a fresh local app without seeded teammates. `--prepare` creates a different pilot with the Planeo crews. `--preview` serves the seeded UI with simulated teammate starts. `--live` uses real local tools. A seeded pilot can start many tool processes. Check each provider in an empty pilot first. Separate pilots do not automatically inherit accounts added to a different Friday installation. Native tool defaults still apply.

The launcher sets **both** `FRIDAY_HOME=<pilot>/friday-data` and `FRIDAY_STATE_DIR=<pilot>/runner`. The latter controls the account registry and Claude picker in this version. Friday stores a single pointer in `<pilot>/runner/claude-settings.json`, normally `~/.friday/claude-settings.json` without the override. The helper calls the upstream settings function and writes only the path. A managed deployment can use this pointer shape.

```json
{"file":"/absolute/trusted/location/bedrock.json"}
```

This is internal state for the pinned version. Use the picker for changes. Do not overwrite a live installation. A different runner state directory alone cannot isolate existing native harness homes. In a business pilot use dedicated OS identities or a clean worker. You can set `CLAUDE_CONFIG_DIR` and `CODEX_HOME` to dedicated, owner-only directories **before** the first login and every launch if your policy permits. A different Claude config directory can select a different macOS Keychain entry. Never copy auth files between accounts.

### ChatGPT and Codex

Verify the current CLI with `codex login status`. Use `codex login` and choose ChatGPT in your browser if necessary. In Friday open **Settings → Coding tools → Codex** and use the account controls to add a second account and sign in separately. Check the identity, then start a fresh thread for each. Do not copy `auth.json` or rely on two browser tabs sharing a login. Friday uses a different Codex home for added accounts, but can link `config.toml` and prior sessions. Keep Azure configuration outside the ChatGPT home.

### Azure has two distinct paths

**Claude Code via Microsoft Foundry.** This needs an actual Claude deployment on the Foundry resource, authorized use of that model and an appropriate Azure role. Start with `az login` and `az account show` in the approved tenant. A managed identity or other configured SDK credential can take priority. Leave Foundry API key and bearer-token variables unset for the Entra default credential chain. Fill in `foundry.json` with the resource name alone and your Sonnet deployment name. Pin additional aliases you use. Test `claude --settings "/absolute/path/foundry.json"` first, then choose the same path in Friday Main. An Azure OpenAI deployment cannot serve this Claude path.

**Codex via Azure OpenAI.** Get the deployment name, Responses API support, v1 endpoint, tenant and permitted authentication method from the Azure owner. Use a separate home. The two supplied TOML files are alternatives. The Microsoft key example uses an environment variable **name** only. Populate it with an approved process-scoped secret manager. The optional Entra example uses a trusted absolute Azure CLI path and the token audience shown in the current Azure v1 documentation. Confirm the required audience for your resource. Do not combine the command and API-key settings. Do not paste a token into TOML.

```bash
# Creates owner-only example files under a new random directory and prints its path
EXAMPLES="$(bash profiles.sh --templates)"
echo "$EXAMPLES"
# Edit the appropriate TOML there with deployment, resource and trusted az path first.
# In a clean terminal, for the Entra example
export CODEX_HOME="$EXAMPLES/azure-codex"
mkdir -m 700 "$CODEX_HOME"
install -m 600 "$EXAMPLES/codex-azure-entra.toml" "$CODEX_HOME/config.toml"
codex features list
codex
```

The CLI can parse a provider and still report “Not logged in” to `codex login status`. Friday checks that command. A custom Azure route may work directly yet fail this preflight or be overridden by a model selection. Never sign in to a personal account merely to get past the check. Keep Azure in its separate CLI until an actual Friday turn and Azure usage record agree. A Friday Code model connection is also a different harness.

### Evidence before saying it works

The following optional probes send one synthetic prompt each and may incur charges. Run only the target you intend to test, in a trusted, clean environment. The probe uses a temporary directory, suppresses response details and checks for an exact marker. Review configured hooks and MCP servers first. A temporary directory does not sandbox a CLI.

```bash
bash providers/probe.sh --send claude "$HOME/.claude/profiles/bedrock.json"
# In a separate personal environment for a direct Claude login
bash providers/probe.sh --send claude
# With the intended CODEX_HOME active
bash providers/probe.sh --send codex
```

Then open a **fresh Friday thread** in Plan mode with the same provider, no sensitive repository and no optional tools. Ask “Reply only PLANEO_OK. Do not read files or call any tools.” Check provider-side model usage or approved invocation telemetry for the correct account, time and deployment. Record only a redacted pass/fail in [results.csv](results.csv). An added account in Friday may use a different home from the shell. A reply alone cannot prove billing identity. Friday treats a recognized Claude cloud provider file as signed in before testing a request. No real AWS, Azure, Anthropic or ChatGPT request was verified in this cloud workspace.

### Enterprise distribution and Shai-Hulud

Random private paths reduce accidental discovery. A malicious dependency running with the same user’s permissions can read that user’s files, discover pointers and steal available credentials. Keep the secret out of every profile, manifest, command line, log and archive.

- Generate a directory with `bash profiles.sh --templates`. It uses a random suffix, mode 0700 and files at 0600. Do not move an existing token-bearing file into the repo. The shared listing shows mode 0644 on the originals. Review local access and use 0600 for personal files if allowed. Do not change centrally managed files without the owner.
- Treat settings files as runnable policy. Hooks, refresh helpers, endpoints, symlinks and plugin references require review. Prefer managed read-only files, checked ownership and approved absolute helper paths. Random paths and 0600 alone cannot protect against a hostile same-user process.
- Build on a disposable worker with no production logins or mounts. Inspect code and lockfiles, pin the revision, use controlled registries and restrict egress. `--ignore-scripts` does not prevent runtime package execution. Friday's terminal backend can attempt an additional PTY installation when no native binding is available. For enterprise distribution vendor an audited native build and prohibit unexpected runtime downloads.
- Run the approved app under a separate identity with short-lived scoped grants, local confirmation and managed fallback rules. Use one worker per trust boundary. Do not ship developer SSH keys, browser sessions, AWS caches, Keychain exports or Friday’s local MCP tokens.

### References

[Settings picker and account behavior](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/runner/claude-settings.ts) · [UI visibility](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/client/SettingsComputer.tsx#L24-L39) · [Account sharing](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/runner/accounts.ts#L7-L23) · [Provider preflight](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/runner/adapters.ts#L4766-L4799) · [Sandbox refusal](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/runner/runner.ts#L919-L925)

[Claude Code on Bedrock](https://code.claude.com/docs/en/amazon-bedrock) · [Claude Code on Foundry](https://code.claude.com/docs/en/microsoft-foundry) · [Codex authentication](https://developers.openai.com/codex/auth/) · [Custom providers](https://developers.openai.com/codex/config-advanced/) · [Microsoft Azure Codex setup](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/codex) · [Azure Responses API](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses)
