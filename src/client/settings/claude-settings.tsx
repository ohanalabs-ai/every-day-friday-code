import { useEffect, useRef, useState } from "react";
import { machineError } from "../GitHubConnect.js";
import { hereApi, pickedMachine } from "../local.js";
import { RouteMark, claudeCloud } from "../cockpit/RouteMark.js";
import { Button, Input } from "../settings-kit.js";
import type { Identity } from "../storage.js";
import { refreshToolLimits } from "../toolLimits.js";
import { MenuButton, type MenuItem } from "../ui.js";
import { SetDialog, SetRow } from "./kit.js";

/**
 * Coding tools › Claude Code settings file (issue 74): the file Friday starts Claude Code with, as `claude --settings` has it, for
 * someone who runs it on Bedrock, say. What is in the file never comes here: only where it is and which provider it names.
 */

interface Picked {
  file: string | null;
  name?: string;
  provider?: string;
  /** What is wrong with it now, so Claude Code can't start. */
  error?: string;
  /** The files in Claude Code's own profiles folder. */
  profiles: { name: string; path: string }[];
}

function useClaudeSettings(identity: Identity, onChange?: () => void) {
  const [now, setNow] = useState<Picked | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let live = true;
    // One that can't say (an older Friday on another computer) has no row.
    hereApi<Picked>(identity, "/api/runner/claude.settings").then((r) => live && setNow(r), () => {});
    return () => void (live = false);
  }, [identity.id]); // eslint-disable-line react-hooks/exhaustive-deps
  /** Picks `file` ("" for none). What was wrong with it, when it wasn't kept. */
  const set = async (file: string): Promise<string> => {
    setBusy(true);
    setError("");
    try {
      const { refused, ...r } = await hereApi<Picked & { refused?: string }>(identity, "/api/runner/claude.settings.set", { method: "POST", body: JSON.stringify({ file }) });
      setNow(r);
      if (refused) return refused;
      onChange?.();
      // Whose limits they are may have changed with it.
      refreshToolLimits(identity, true);
      return "";
    } catch (e) {
      return machineError(e);
    } finally {
      setBusy(false);
    }
  };
  return { now, error, busy, set, pick: (file: string) => void set(file).then(setError) };
}

const LABEL = "Claude Code settings file";
const HELP = "Friday starts Claude Code with this file, as claude --settings does. Use it to run on Bedrock, Vertex or Foundry. Accounts you added in Friday keep their own sign-in.";

/** `refresh`: the tools are looked at again, since the file can sign Claude Code in. */
export function ClaudeSettingsRow({ identity, refresh }: { identity: Identity; refresh?: () => void }) {
  const s = useClaudeSettings(identity, refresh);
  if (!s.now) return null;
  const wrong = s.error || s.now.error;
  return (
    <SetRow icon={<RouteMark tool="claude" cloud={wrong ? undefined : claudeCloud(s.now.provider)} />} label={LABEL} setting="claude-settings" help={HELP} meta={s.now.provider} sub={wrong ? <span className="set-row-sub-bad" role="alert">{wrong}</span> : undefined}>
      <Choose s={s} />
    </SetRow>
  );
}

/** The same in a search's results, which has no line of its own for what went wrong. */
export function ClaudeSettingsControl({ identity }: { identity: Identity }) {
  const s = useClaudeSettings(identity);
  const wrong = s.error || s.now?.error;
  if (!s.now) return null;
  return (
    <>
      {wrong && (
        <span className="set-unsaved" role="alert">
          {wrong}
        </span>
      )}
      <Choose s={s} />
    </>
  );
}

function Choose({ s }: { s: ReturnType<typeof useClaudeSettings> }) {
  const [asking, setAsking] = useState(false);
  const [typed, setTyped] = useState("");
  const [wrong, setWrong] = useState("");
  const file = useRef<HTMLInputElement>(null);
  const { file: at, name, profiles } = s.now!;
  // The desktop app can say where a file picked in its dialog is; a browser can't, nor for a file on another computer.
  const pathOf = pickedMachine() ? undefined : window.fridayDesktop?.pathForFile;
  const listed = profiles.some((p) => p.path === at);
  const items = (): MenuItem[] => [
    { label: "None", checked: !at, onSelect: () => s.pick("") },
    ...profiles.map((p) => ({ label: p.name, checked: p.path === at, onSelect: () => s.pick(p.path) })),
    !!at && !listed && { label: name!, title: at, checked: true, onSelect: () => s.pick(at) },
    { label: "Choose a file…", icon: "file" as const, onSelect: () => (setWrong(""), setTyped(at && !listed ? at : ""), setAsking(true)) },
  ];
  const save = async () => {
    if (!typed.trim()) return;
    const no = await s.set(typed);
    setWrong(no);
    if (!no) setAsking(false);
  };
  return (
    <>
      <MenuButton label={`${LABEL}: ${name ?? "None"}`} text={name ?? "None"} items={items} end fit={200} />
      <SetDialog open={asking} onOpenChange={setAsking} title={LABEL}>
        <form
          className="set-file-form"
          onSubmit={(e) => {
            e.preventDefault();
            void save();
          }}
        >
          <Input aria-label="Path to the file" placeholder="~/.claude/profiles/bedrock.json" className="font-mono" autoFocus spellCheck={false} value={typed} onChange={(e) => setTyped(e.target.value)} />
          {wrong && (
            <div className="set-row-sub set-row-sub-bad" role="alert">
              {wrong}
            </div>
          )}
          <div className="set-file-acts">
            {pathOf && (
              <>
                <input ref={file} type="file" accept=".json,application/json" hidden onChange={(e) => e.target.files?.[0] && setTyped(pathOf(e.target.files[0]))} />
                <Button type="button" variant="secondary" size="sm" onClick={() => file.current?.click()}>
                  Browse…
                </Button>
              </>
            )}
            <Button type="submit" size="sm" disabled={!typed.trim() || s.busy}>
              Use this file
            </Button>
          </div>
        </form>
      </SetDialog>
    </>
  );
}
