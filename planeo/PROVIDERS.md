# Personal and enterprise harnesses

A Claude or Codex icon identifies the program. Its **AWS**, **Google** or **Azure** overlay identifies the configured provider. A badge cannot prove authentication, billing, entitlement or successful inference. A ChatGPT subscription and a cloud deployment have separate login and billing paths.

| Route | Claude Code Main | Codex Main |
|---|---|---|
| Local | Existing Claude login or Friday’s native settings-file picker | Existing ChatGPT login. Added Codex accounts use separate login homes. |
| AWS | [Bedrock JSON](templates/bedrock.json) passed as one `--settings` argument | [Managed provider](templates/aws-enterprise.json) using `amazon-bedrock` or `amazon-bedrock-runtime` |
| Google | [Vertex JSON](templates/vertex.json) and Application Default Credentials | [gcp](templates/google-enterprise.json), project, location and ADC |
| Azure | [Microsoft Foundry JSON](templates/foundry.json) for a deployed Claude model | [Azure OpenAI](templates/azure-enterprise.json) with Responses support and the approved Azure CLI |

## One existing Bedrock file, two local harnesses

1. Confirm `claude --settings "$HOME/.claude/profiles/bedrock.json"` works from the same terminal. Check `/status`. Keep your valid JSON. No renaming is necessary. For a single override in local mode, select that file in **Settings → Coding tools → Claude Code settings file**. This picker applies to Main. Added Claude accounts retain independent logins. Selecting None removes the override. Existing shell and managed settings can still select a provider.
2. Create a new private pilot or reuse one initialized by the [quick start](README.md). The generated `enterprise.json` is private to this pilot. Its default Claude path already points at that Bedrock file. Replace the Codex profile, region and model with approved values. Codex and Claude model IDs may differ. The Codex deployment must support the requested API.
3. Authenticate AWS through your approved SSO or credential process. If applicable, use the commands below. Verify each profile if the tools use different ones. Never paste temporary credentials into Friday.

```bash
PILOT="$HOME/planeo-friday-aws"
bash planeo/run.sh init "$PILOT"
# Edit the newly created file outside the checkout.
nano "$PILOT/enterprise.json"
aws sso login --profile YOUR_PROFILE
aws sts get-caller-identity --profile YOUR_PROFILE
bash planeo/run.sh validate "$PILOT"
bash planeo/run.sh start "$PILOT" enterprise
```

`validate` checks the referenced settings and creates a private managed Codex home. It makes no model call. A changed generated TOML is refused. Create a fresh pilot when changing the deployment or cloud. Reuse the old pilot for ongoing work.

### Optional AWS session file

Register an **AWS shared credentials INI file** supplied by an approved broker. The selected profile section must contain the temporary access key ID, secret access key and session token together. An isolated `AWS_SESSION_TOKEN` string cannot sign AWS requests by itself. A cached SSO JSON file, a JWT, a Claude settings JSON and a ChatGPT auth file serve different purposes. Never submit any of them to chat.

```bash
bash planeo/run.sh choose-file "$PILOT" "$HOME/.aws/credentials"
bash planeo/run.sh validate "$PILOT"
bash planeo/run.sh start "$PILOT" enterprise
```

Only a reference is saved. Use **AWS session file** beside the enterprise switch to opt in or out on the next launch. The toggle appears when a file is registered. An explicit `start "$PILOT" enterprise` selects a registered file. `start "$PILOT"` honors the staged UI selection. Remove the reference with `bash planeo/run.sh choose-file "$PILOT" none`. No credential file is removed. Cloud SDKs resolve profiles, refresh and expiry. Friday checks ownership and access, and never parses the INI secrets. Ensure the SDK actually selects the intended profile. A named SSO profile or credential helper may take precedence over a shared file.

The enterprise pilot sets `AWS_SHARED_CREDENTIALS_FILE` on the relevant harness child only. Profile identifiers come from the Claude JSON and Codex configuration. The launcher does not put session secrets in arguments, UI state or the repo. Use a private 0700 directory, 0600 credential files and a separate test identity. A random directory cannot protect secrets against code running as the same OS user. Treat settings, hooks, dependencies and login helpers as executable policy. Do not grant a remote agent access to the human shell.

## Google and Azure pilots

Start a fresh `init` directory for each variant. Copy one enterprise template over that new directory’s untouched template with `install -m 600`. Edit its Claude settings path and Codex fields. Copy and edit the matching Claude example outside Git if needed. It is valid to mix providers, such as Claude on Bedrock and Codex on Azure. The two overlays follow the two configured routes.

- **Google** uses `gcloud auth application-default login` on approved development machines. Set the actual project, model, Claude region and Codex location. Confirm the active project’s model permissions.
- **Azure** uses `az login` and `az account show` in the intended tenant. Verify the absolute trusted path to `az`, resource name, deployment and Responses v1 endpoint. Confirm the configured Entra token audience with the resource owner. The Azure example uses `https://ai.azure.com/.default`. Claude uses the separate Foundry resource and Sonnet deployment. Azure OpenAI does not authenticate a ChatGPT subscription.
- **Codex compatibility** requires a CLI with the selected model provider, app-server and relevant authentication method. Friday requests the configured provider and deployment on thread initialization. A missing or mismatched response stops the first turn. The legacy exec fallback is disabled in enterprise mode. A native `codex login status` may report signed out when cloud SDK credentials are in use. This pilot reports that status as unknown.

## Verify before sharing a demo

Use **Main** in enterprise mode. Added accounts and host-profile sandbox launches are refused for those harnesses. The pilot keeps separate app and harness directories. This is not a security boundary for local code. Avoid paired computers, other models, automatic failover, shared production repositories, production credentials and autonomous approvals.

Run `node --import tsx planeo/checks/codex.mjs` for a real CLI configuration read with four isolated synthetic homes. For a live check, use a fresh local coding thread in Plan mode for each harness. Ask for only `PLANEO_OK` with no tools or file access. This may incur charges. Correlate the provider’s own activity record with the approved account, model or deployment, region and time. A CLI login check or answer alone proves too little. The optional [direct CLI probe](checks/probe.sh) uses its launching shell’s environment, independently of Friday.

[Codex advanced configuration](https://developers.openai.com/codex/config-advanced/) · [AWS credentials](https://docs.aws.amazon.com/sdkref/latest/guide/file-format.html) · [Claude Bedrock](https://code.claude.com/docs/en/amazon-bedrock) · [Claude Vertex](https://code.claude.com/docs/en/google-vertex-ai) · [Claude Foundry](https://code.claude.com/docs/en/microsoft-foundry) · [Azure Codex](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/codex) · [Friday issue #74](https://github.com/splashxmoon/friday-code/issues/74)
