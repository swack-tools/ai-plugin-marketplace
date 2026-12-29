## Install in the Claude apps

In Claude Desktop 20.5529.0, open **Plugins → Add → Add marketplace → Add from a repository**. Enter the following repository, select it, and click **Sync**.

```text
swack-tools/ai-plugin-marketplace
```

Install **Vale**, **Trakt MCP**, **Token Max**, **Colab Pilot**, **Agent Relay**, **AIO CRW**, or **AIO CRW - Nightly**. Claude.ai uses the same account-level plugin manager when marketplace plugins are available to your plan/organization. Organization admins may need to approve plugins or connectors.

## Install with the Claude command-line tool

```sh
claude plugin marketplace add swack-tools/ai-plugin-marketplace
claude plugin install vale@swack-tools-community
claude plugin install trakt-mcp@swack-tools-community
claude plugin install token-max@swack-tools-community
claude plugin install colab-pilot@swack-tools-community
claude plugin install agent-relay@swack-tools-community
```

Install only the plugins you want. Start a new session after installing. For a project installation, add `--scope project` to the plugin install command.

## Codex installation

Add the marketplace from a terminal:

```sh
codex plugin marketplace add https://github.com/swack-tools/ai-plugin-marketplace.git
```

Then install from the Codex app's **Plugins** screen, or use the command-line tool:

```sh
codex plugin add vale@swack-tools-community
codex plugin add trakt-mcp@swack-tools-community
codex plugin add token-max@swack-tools-community
codex plugin add colab-pilot@swack-tools-community
codex plugin add agent-relay@swack-tools-community
```

Restart or start a new Codex chat after installation. Codex Desktop and command-line tool use the same marketplace catalog.

### Verify the selected channel

Choose **AIO CRW** or **AIO CRW - Nightly** in **Swack Tools Community**.
To install from the command line, run the command for your channel.

```sh
# Stable
codex plugin add aio-crw@swack-tools-community

# Nightly
codex plugin add aio-crw-nightly@swack-tools-community
```

Start a new local chat for each channel. For stable, ask “Use only
`crw_scrape` from `aio-crw` to fetch `https://example.com` with
`renderJs` set to false. Report the page title, HTTP status, and server.”
For nightly, replace `aio-crw` with `aio-crw-nightly`.

If Codex asks for approval, check the server and URL first. Expand the tool
call and check the server name. Both channels use `crw_scrape`, so the tool
name alone can't tell you which channel ran.

In ChatGPT Desktop (Codex 26.1218.102019) on macOS, both tests returned
**Example Domain** with HTTP 200. Your installed versions may differ.

- **AIO CRW** version `0.0.14` used `aio-crw`.
- **AIO CRW - Nightly** version `0.0.0-nightly.20261229.52590434058.1`
  used `aio-crw-nightly`.

## Antigravity installation

Install **Colab Pilot** or **Agent Relay** directly in Antigravity:

```sh
agy plugin install https://github.com/swack-tools/colab-pilot-ai-plugin
agy plugin install https://github.com/swack-tools/agent-relay-ai-plugin
```

## Choose a release channel

Start a CRW server and install Node.js 22 or later. The
[desktop installer](https://swack-tools.github.io/crw-build-aio-mcp/) can set
the server URL for you. For a manual installation, set `CRW_API_URL` in the
client environment. The stable plugin defaults to `http://127.0.0.1:3000`.
The nightly plugin defaults to `http://127.0.0.1:3001`.

After adding the marketplace, run the command for your client.
Use `aio-crw-nightly` in place of `aio-crw` for the nightly channel.

```sh
claude plugin install aio-crw@swack-tools-community
codex plugin add aio-crw@swack-tools-community
```

In Antigravity, extract the Antigravity ZIP from your channel's download page.
Open the extracted folder in a terminal and run `agy plugin install .`
Restart your client and ask it to use `crw_scrape` on `https://example.com`.
In Antigravity 2.43.1, open **Plugins → Installed** on **This computer** and search for `aio-crw`.
Open a card to check its version. In a local conversation, expand **Worked for → Explored**.
Check for `aio-crw_crw` on stable or `aio-crw-nightly_crw` on nightly and the title **Example Domain**.
Use `agy plugin uninstall aio-crw` to remove stable or `agy plugin uninstall aio-crw-nightly` to remove nightly.

Each successful nightly publishes a new version. The site rebuilds every six hours and can show an older download.
Compare the version with [Releases](https://github.com/swack-tools/crw-build-aio-mcp/releases).
The nightly installer with marketplace support checks for updates on the first MCP connection each day.
Restart the app and check the installed version before testing again. Enable automatic updates in
clients that support them or use the update commands below. For a direct
installation, download the latest archive. Install it again.

Form actions also require `scripts/browser-act.sh` and `scripts/browser-act.js`
from a CRW source checkout or the installed release bundle. Run the script from
that folder with access to the running chrome-stealth container. For Docker,
set `CRW_EXEC=docker`. For Kubernetes, use the correct context and set
`CRW_NAMESPACE` if the namespace differs from `crw`.

## Upload a plugin archive

Open a plugin page and choose its verified release download for your client. A release becomes available here after both client archives pass verification.

- **Claude web or Desktop.** Open **Customize → Plugins** and use the custom plugin upload option. Upload the plugin's Claude ZIP. Plugins are available on paid Claude plans; see [Claude's plugin guide](https://support.claude.com/en/articles/13837440-use-plugins-in-claude).
- **ChatGPT web.** Open `Admin → Plugins → Add → Upload plugin` and select the plugin's Codex ZIP. This option requires upload access or eligible workspace owner or administrator permissions and may not be available in every workspace. See [OpenAI's plugin instructions](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt-and-codex).

For Codex Desktop and command-line tool, use the marketplace installation steps in this guide. Workspace plugin availability and upload permissions depend on your account and organization settings.

## Update or remove

Update from the client’s **Plugins** settings, or run:

```sh
# Claude Code
claude plugin marketplace update swack-tools-community
claude plugin update vale@swack-tools-community
claude plugin uninstall vale@swack-tools-community --scope user

# Codex
codex plugin marketplace upgrade swack-tools-community
codex plugin add vale@swack-tools-community
codex plugin remove vale@swack-tools-community
```

Replace `vale` with `trakt-mcp`, `token-max`, `colab-pilot`, `agent-relay`, `aio-crw`, or `aio-crw-nightly` as needed. Review each plugin repository for its permissions and connection requirements.


## Import a marketplace in an eligible workspace

ChatGPT workspace administrators can import a GitHub marketplace when the workspace provides that option. Follow [OpenAI's marketplace import guide](https://help.openai.com/articles/20001504) for repository access and sync requirements. Availability and plugin runtime support depend on the workspace. A plugin marked **Desktop only** cannot run in the web app. Uploading a ZIP does not complete authorization for its included apps.
