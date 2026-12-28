# Model routes and workstation identity

## Isolated preflight

Follow [the native pilot prerequisites](README.md). Use a clean partner OS account with no production logins, SSH agent, cloud variables, project hooks or package credentials. Compozy profiles share the OS login. Use one disposable root per route pair. The same provider overlay applies to both profiles and to the CTO's Codex process. Use separate machines or delegated gateway identities for real boundaries.

Review the npm packages and their transitive dependencies before execution. The commands below pin the two top-level adapters. Retain the generated lockfile in the trusted build environment and use `npm ci --ignore-scripts` for repeats.

```bash
umask 077
export ACP="$HOME/.local/planeo-acp"
mkdir -p "$ACP"
(cd "$ACP" && npm install --ignore-scripts --save-exact @agentclientprotocol/claude-agent-acp@0.120.1 @agentclientprotocol/codex-acp@2.18.0)
export ADAPTERS="$ACP/node_modules/.bin"
python3 planeo/platform/adapters.py "$ADAPTERS"
```

Both actual ACP v1 handshakes passed in isolated temporary homes with Node 24.22.3. Codex advertised `api-key` and `chat-gpt`. Claude returned an empty method list for this initialize request. It still uses the Claude Agent SDK. The probe sends no prompt, requests no account login and reads no operator configuration files. Only run vetted packages. An isolated HOME cannot protect the rest of the machine.

## Select a pair

Start a new PR 1 native pilot and stop it before adding model configuration. The following example selects direct Claude Code and direct Codex. To choose a different route, prepare the prerequisites below and add the matching flags to `provider_config.py`. Do this once per fresh pilot. Keep all `LAB_*` variables available before each start.

```bash
export NATIVE="$HOME/.planeo-provider-one"
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" init --native --port 43912
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" stop
python3 planeo/platform/provider_config.py --bin "$ADAPTERS" > "$NATIVE/routes.toml"
cat "$NATIVE/routes.toml" >> "$NATIVE/runtime/config.toml"
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" cli config validate --json
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" start
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" reopen
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" cli provider inspect claude --profile demo-website
python3 "$PILOT/planeo/setup.py" --root "$NATIVE" cli provider inspect codex --profile demo-presentation
```

On **http://127.0.0.1:43912/** select the desired profile. Start a **fresh** session on a new worktree from Agents after changing providers. Existing sessions retain earlier selections. Verify the effective adapter, account, deployment, region and billing identity with one approved synthetic question and the provider's independent activity evidence. Stop on any mismatch. A generated model label does not verify routing. Keep the session terminal free of credentials. Native `session_env` declarations can also reach integrated terminal commands.

## Account choices

- **Direct.** Sign into the installed official Claude Code CLI and Codex CLI with the intended operator accounts, using `claude auth login` and `codex login`. Verify locally with `claude auth status` and `codex login status`. Do not copy a ChatGPT browser session or export refresh tokens. An interactive `claude --settings FILE` command is not an ACP server. The reviewed Claude ACP adapter accepts `CLAUDE_CONFIG_DIR` and reads user, project and local settings. It does not establish a dedicated per-session credential-file selector. Only use trusted projects.
- **Claude on Bedrock.** Use `--claude bedrock --claude-model "$APPROVED_MODEL"` with the AWS steps below. The adapter selects Bedrock through an environment switch. Confirm that your model ID or inference profile is available in the selected region.
- **Claude on Vertex.** Use `--claude vertex --claude-model "$APPROVED_MODEL"` with the GCP steps below. Never set both Bedrock and Vertex switches. The reviewed route function checks for a nonempty value, including the string `0`. Use an unset variable for the inactive switch.
- **Codex on Bedrock.** For an approved Codex release with the Amazon Bedrock provider, prepare the AWS environment and a new private `LAB_CODEX_HOME` directory. Set `LAB_MODEL_PROVIDER=amazon-bedrock` and select `--codex bedrock --codex-model "$APPROVED_MODEL"`. Check adapter and endpoint support for that exact model before any paid turn. This route is a configuration experiment.
- **Azure or local Ollama.** Follow the isolated Codex provider examples below.
- **Gemini and Antigravity.** In a separate native pilot use Compozy's Agents view to create a new role using the built-in `gemini` or `agy` provider and approved `gemini --acp` or `agy acp` binary. Follow that provider's own sign-in instructions. Neither the GCP project nor ADC guarantees an Antigravity entitlement. No automated credentials or support for a custom Azure Claude route is claimed.

## Alohomora

Reviewed [ohanalabs-ai/alohomora at cdc6bffe](https://github.com/ohanalabs-ai/alohomora/tree/cdc6bffe31248e1701780f8c0e60cc7dba84760f/alohomora). Use the reviewed fork in a separate trusted environment. Use approved, nonproduction sections in `~/.alohomora/config.ini`. Replace all sample labels with partner-specific sandbox names. No credentials are needed for the default fixture test.

**AWS.** [keys.py](https://github.com/ohanalabs-ai/alohomora/blob/cdc6bffe31248e1701780f8c0e60cc7dba84760f/alohomora/keys.py) writes STS fields and expiration under the configured destination profile in `~/.aws/credentials`. The Alohomora section and output profile can differ. The writer can rewrite the credentials file. Use a disposable OS account, `umask 077` and private file permissions. Keep any long-term source profile separate from the session destination.

```bash
umask 077
alohomora --alohomora-profile partner-sandbox
export LAB_AWS_PROFILE=partner-sandbox-session
export LAB_AWS_REGION=us-west-2
aws sts get-caller-identity --profile "$LAB_AWS_PROFILE"
export LAB_CLAUDE_CONFIG_DIR="$HOME/.claude-bedrock-lab"
mkdir -p -m 700 "$LAB_CLAUDE_CONFIG_DIR"
export LAB_CLAUDE_CODE_USE_BEDROCK=1
```

Complete MFA only in the approved login flow. Check the returned identity privately. Use the output profile, never temporary AWS keys, in configuration. Refresh on expiry. The generated config passes `LAB_AWS_PROFILE` as `AWS_PROFILE` and similarly for the region and other switches.

**Google.** Alohomora runs `gcloud auth login --configuration … --update-adc`. It checks account/domain and credential freshness when configured, then selects project and quota project. The login itself can already have changed local ADC if the identity check fails. Do not proceed after a mismatch. A quota-project warning can remain despite successful login.

```bash
alohomora gcp login partner --dry-run
alohomora gcp login partner
export LAB_GOOGLE_APPLICATION_CREDENTIALS="$HOME/.config/gcloud/application_default_credentials.json"
export LAB_CLAUDE_CONFIG_DIR="$HOME/.claude-vertex-lab"
mkdir -p -m 700 "$LAB_CLAUDE_CONFIG_DIR"
export LAB_CLAUDE_CODE_USE_VERTEX=1
export LAB_ANTHROPIC_VERTEX_PROJECT_ID=partner-sandbox
export LAB_CLOUD_ML_REGION=us-east5
```

Confirm the actual ADC path from your own login. For an approved sandbox GKE check run `alohomora k8s --gke partner-sandbox`. The default file is `~/.local/state/planeo/ops/kube/partner-sandbox.yaml`. Verify its mode is 0600. The exec plugin obtains credentials dynamically. Do not distribute it to the agents. Use a read-only gateway identity. Local kind runs use their own kubeconfig and never need this step.

## Azure and local providers for Codex

Set `LAB_CODEX_HOME` to a new private directory outside the repository. Put only approved configuration in its `config.toml`. The adapter consumes `MODEL_PROVIDER`. Its API configuration must match the provider key. The following is a template for a deployment that supports Azure OpenAI v1 Responses and accepts an API key.

```toml
model_provider = "partner_azure"
[model_providers.partner_azure]
name = "Partner Azure"
base_url = "https://REPLACE.openai.azure.com/openai/v1"
wire_api = "responses"
env_http_headers = { "api-key" = "AZURE_OPENAI_API_KEY" }
requires_openai_auth = false
```

Use `export LAB_MODEL_PROVIDER=partner_azure` and `--codex azure --codex-model "$DEPLOYMENT_NAME"`. The fragment binds `AZURE_OPENAI_API_KEY` via `vault:providers/codex/azure` at user scope. After startup, pipe an approved secret manager's output directly to `python3 "$PILOT/planeo/setup.py" --root "$NATIVE" cli secret set providers/codex/azure --profile default --value-stdin`. Verify the binding in the launch profile before sending any prompt. A user binding is shared across profiles. Restrict this lab to one operator and one sandbox. Remove the credential afterwards with `secret rm providers/codex/azure --profile default`. Never put a key in the TOML. Enterprise Entra-only gateways need their own short-lived token exchange. A ChatGPT account does not confer Azure access.

For an Ollama deployment supporting Responses, set `LAB_MODEL_PROVIDER=partner_local`, choose `--codex ollama --codex-model "$LOCAL_MODEL"` and use a separate configuration file.

```toml
model_provider = "partner_local"
[model_providers.partner_local]
name = "Local Ollama"
base_url = "http://127.0.0.1:11434/v1"
wire_api = "responses"
requires_openai_auth = false
```

## Local skill smoke test

Start a trusted local Responses-compatible llama.cpp server with a model named `model.gguf` and at least 12k context. Run this command with its actual loopback port. The script creates a private Codex home and one tiny synthetic skill, disables web search, memories and subagents and uses a read-only sandbox. It sends only a synthetic CODEOWNERS request.

```bash
CODEX_BIN="$ADAPTERS/codex" LAB_PORT=18982 SKILL_LAB="$HOME/.planeo-skill-one" bash planeo/platform/local-skill.sh
```

A real Codex CLI 0.180.0 run with this configuration selected GitHub Reviewer. It consumed 4,910 input and 17 output tokens with zero cache hits and added prose despite a name-only instruction. The 4k run failed because the prompt exceeded context. Treat incorrect answer formatting as a validation failure before any routing decision. One trial does not establish a performance advantage.

## What is verified

The two ACP handshakes passed. Compozy `config validate` accepted all 12 Claude/Codex route combinations using synthetic model labels. The Claude adapter's provider selector returned Anthropic, Bedrock and Vertex in isolated environment tests. Alohomora's GCP dry-run and account checks, GKE static-credential audit and AWS synthetic credential file write ran on disposable profiles. The AWS writer produced mode 0600 under `umask 077`. No cloud model call, browser login, tenant selection, deployed OAuth gateway or live Kubernetes access was exercised. Verify each externally before onboarding.

Sources include [Compozy providers](https://compozy.com/docs/agents/providers), [Vault overrides](https://compozy.com/docs/profiles/credentials), [Claude ACP](https://www.npmjs.com/package/@agentclientprotocol/claude-agent-acp/v/0.120.1) and [Codex ACP](https://www.npmjs.com/package/@agentclientprotocol/codex-acp/v/2.18.0).
