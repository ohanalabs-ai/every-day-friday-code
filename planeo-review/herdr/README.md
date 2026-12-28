# Rehearse a customer workspace in Herdr App

[Vote](screens/planeo.png) · [Boutique](screens/boutique.png) · [Standard](screens/main.png) · [Terminal focus](screens/terminals.png) · [Officetime](screens/office-full.png) · [Orrery](screens/orrery.png) · [Darkroom](screens/darkroom.png) · [Test record](../evidence/verified/herdr.txt)

![Two crews, the Vote shell, activity and evidence links](screens/planeo.png)

Use this to decide **how to present the same work**. It runs inside Herdr App. Use [Alma](../evidence/alma/README.md) for the Planeo board, worktrees, reviewer and signed rehearsal. Both hosts use Herdr Core. The two mods in this directory run only in Herdr App. The Herdr-only rehearsal uses two real shells, static ticket text and six Python processes reporting synthetic states. It never launches a model, checks out a repository, calls Kubernetes or issues approvals.

## Start from a clean account

1. Use a disposable desktop account with no other Herdr sessions, connected machines, logged-in providers, credentials or agent forwarding. Use Python 3.11+ and a trusted PATH. Install [Herdr App](https://github.com/herdrdev/herdr-app#installation) and [Core](https://github.com/herdrdev/herdr-core) through the reviewed upstream distribution. On an Apple Silicon Mac the documented App command is `brew install --cask herdr-app`. Verify the installed versions. Linux virtual display tests used Herdr App 0.1.21 and hc 0.1.23. Use the release checksums for your OS. A current package manager may supply a different version.
2. From the directory containing the decision lab `index.html` start the loopback viewer. Keep the terminal open. Do not serve a parent directory with other files.

```bash
python3 -m http.server 43971 --bind 127.0.0.1 --directory "$PWD"
```

3. Open a second terminal in that same directory. Run the following once. The installer refuses an existing path. It copies two local mods and one layout, turns off telemetry and updates for this profile and downloads nothing. `HERDR_APP_HOME` is a UI profile. Your Core daemon, shell environment and OS permissions can still be shared. Keep separate users for the decision trial and real work.

```bash
umask 077
export HERDR_APP_HOME="$HOME/.planeo-herdr-test"
export HERDR_APP_NO_UPDATE=1
python3 herdr/install.py --home "$HERDR_APP_HOME"
herdr-app
```

4. Dismiss the welcome panel with its ×. Leave the new window empty. From a third terminal in the same directory run the following. If Herdr offers to install or update a component, verify the version and source first.

```bash
export HERDR_APP_HOME="$HOME/.planeo-herdr-test"
export HERDR_APP_NO_UPDATE=1
herdr-app status
herdr-app ls
hc ls --json
python3 herdr/rehearse.py --start-disposable
```

The script checks for empty Core and App sessions. It creates `demo-website` (VOTE-18) and `demo-presentation` (SHOP-42), one Principal shell in each, a Crew desk pane and three additional tabs per crew. The two plain rehearsal directories have no Git history. States use Herdr's OSC 7501 protocol. Fixture processes wait for 30 minutes. The GitHub completion can settle to idle when viewed. Shell prompts and colors depend on your environment. The script refuses to seed twice.

## Run the interview

- In **Crew desk** select the other workspace. Read the ticket and hold reason in its terminal. The pane lists up to four spaces and counts reporting agents across them. The top bar shows the active space, up to eight signals and aggregate counts. Select a signal to focus the reporting agent. **Enable motion** animates working signals without audio capture. **Exit layout** restores the normal view.
- **Choose a layout** opens the [customer interview](http://127.0.0.1:43971/#layouts). **Archify evidence** opens the [five evidence diagrams](http://127.0.0.1:43971/#architecture). These open the local browser. The maps are fixed trial artifacts. A page on that port cannot switch layouts or send a terminal command through this integration. Start the server yourself before using the links.
- To attach the panel to a different rehearsal tab, use the command palette entry **Planeo · Layouts and architecture** or run `herdr-app do pane.split --direction right --mod planeo-views` with the intended terminal focused.
- **Cmd+Shift+L on macOS** or **Ctrl+Shift+L on Linux** cycles installed layouts with default keys. The filename without `.json` is the CLI name. Switching affects the current window. It does not assign a permanent layout per crew. To select explicitly, run one of these commands in the operator terminal.

```bash
herdr-app do layout.switch --name planeo
herdr-app do layout.switch --name terminals
herdr-app do layout.switch --name main
```

## Verify and stop

```bash
herdr-app check "$HERDR_APP_HOME/mods/planeo-views"
herdr-app check "$HERDR_APP_HOME/mods/planeo-status"
python3 tools/test_herdr.py "$HOME/planeo-check-1"
herdr-app do layout.switch --name planeo
herdr-app ls
```

The check saves sensitive window captures to a **new** folder and compares all eight session identities at each step. Run it on fake data only. It returns to Vote in the main layout. Close the window, inspect `hc ls --json`, relaunch `herdr-app` with the same environment and compare `herdr-app ls`. In testing even the pane IDs matched. This is window persistence on a running host. Reboot, multi-machine recovery and production approval persistence remain untested. Reloading mods produced scheduler warnings about old timer tasks. Stress-test reloads and idle power before release.

When finished, close the rehearsal window and use `hc ls --json` to identify only the entries under this profile's `rehearsal` directory. Use `hc kill ADDRESS` for each identified test terminal. Check again. Only in an isolated test account with no other work, use `hc server stop --json`. Stop the viewer with Ctrl+C. For normal sessions, closing Herdr alone leaves Core running.

## Optional third-party trials

Community code is excluded from installation. [The pinned revisions](../evidence/verified/layouts.txt) and [layout file hashes](../studio/layouts.js) describe exactly which sources to inspect. Checkout [Officetime](https://github.com/Skaanning/officetime/tree/24b4bc2bd27ea7763c6696c7e6d1a49277e5150a) and [Herdr Layouts](https://github.com/isaacin42/herdr-layouts/tree/73bf616382d6b5c0ae5f73edf3cd122c4f51cda9) outside your app directory. Read each recipe, helper and dependency. Before adding them to a disposable profile, review the matching files below. Preserve relative paths inside the profile. Never replace shipped files.

| Source directory | Layout | Other files |
| --- | --- | --- |
| Officetime root | `layouts/office-full.json` | `mods/office-top/` |
| Herdr Layouts `orrery/` | `layouts/orrery.json` | `mods/orrery/` and `themes/orrery.json` |
| Herdr Layouts `darkroom/` | `layouts/darkroom.json` | `mods/darkroom/` and `themes/darkroom.json` |

Use `herdr-app check` on the installed mod directories. With all three present in a disposable fixture session only, run `python3 tools/test_herdr.py "$HOME/planeo-check-2" --reviewed-community`. **Darkroom Pull sends Enter.** Do not connect a privileged session, leave a real prompt waiting or enable it in a partner profile. Officetime fills the window. Keep the explicit switch to `main` available.

The pane lists an operator-selected subset in [planeo-views/main.js](planeo-views/main.js). This is a visibility preference. The built-in shortcut can cycle through every installed layout. Enforce trust by restricting what gets installed and by isolating execution. The [upstream security guide](https://github.com/herdrdev/herdr-app/blob/81f54e075ab7a7e9c8bceb7f663c6570fa0c6799/docs/security.md) explicitly grants mods access to files, processes and network requests. See also [commands](https://github.com/herdrdev/herdr-app/blob/81f54e075ab7a7e9c8bceb7f663c6570fa0c6799/docs/commands.md#layoutswitch) and the [layout guide](https://github.com/herdrdev/herdr-app/blob/81f54e075ab7a7e9c8bceb7f663c6570fa0c6799/defaults/AGENTS.md).
