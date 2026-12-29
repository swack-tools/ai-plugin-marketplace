# Plugin marketplace

A shared marketplace for Vale, Trakt MCP, Token Max, Colab Pilot, Agent Relay, and AIO CRW plugins
for Claude, Codex, and Antigravity. Use `swack-tools/ai-plugin-marketplace` in Claude or Codex.
Install directly in Antigravity.

See the [catalog and installation guide](https://ai.swacktech.com/) for capabilities,
examples, and available release downloads.

## Install the marketplace and plugins

In Claude Desktop 20.5529.0, open **Plugins → Add → Add marketplace → Add from a repository**.
Enter `swack-tools/ai-plugin-marketplace`, select the repository, and click **Sync**.

![Check the repository before syncing](site/assets/claude-sync.png)

Choose **Aio crw** for stable or **Aio crw nightly** for nightly. Check the version beside **Added**.

![Both channels in Claude Desktop](site/assets/claude-catalog.png)

In Codex, open **Plugins** and select **Swack Tools Community** after adding
the catalog. In a fresh local chat, ask `aio-crw` (stable) or `aio-crw-nightly`
(nightly) to use `crw_scrape` on `https://example.com`. Check the server name
in the tool call and look for **Example Domain** in the response.
See [Verify the selected channel](content/install.md#verify-the-selected-channel) for
the tested versions and commands.

In Antigravity, install the archive directly and check **Plugins → Installed** on **This computer**.

![Search for aio-crw to see both channels in Antigravity](site/assets/agy-installed.png)

Read the [installation steps](content/install.md) for commands and updates.
Select **AIO CRW** for stable releases or **AIO CRW - Nightly** for daily builds.

[Maintain the catalog](docs/maintaining-catalog.md) ·
[Source attribution](docs/attribution.md)
