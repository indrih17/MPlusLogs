# Changelog

## MPlusLogs 0.9.1

- Add support for World of Warcraft Retail 12.1.7.

## MPlusLogs 0.9.0 / Companion 1.1.0

- Prefer public season logs with a matching main WCL role over empty-season realm candidates, including searches without a listing key level.
- Parse compact and timed key titles such as ARAK+21 and +21++ push; reset failed download status on Ctrl+C and highlight receipt on Ctrl+V.
- Append actual WCL response failures to a rotating local journal; exclude network failures, timeouts, quota exhaustion, hidden or missing profiles, cached failures and propagated batch errors.
- Add /mpl errors to copy up to 20 recent journal records without WCL sign-in; retain exports for manual copying when the clipboard changes or is busy.
- Make /mpl results print usage guidance instead of searching for a character named results; recommend Companion 1.1.0.
- Offer shared API sign-in first and keep personal API optional; raise the shared local rolling-hour guard from 120 to 1000 requests while retaining the personal guard of 3600.
- Update the project description and publish the Russian changelog in CHANGELOG.ru.md.

## MPlusLogs 0.8.0 / Companion 1.0.34

- Exclude unknown-realm candidates without public season logs above +10 and improve listing key-level detection.
- Style realm choices with the selected appearance palette and fonts.
- Remove the candidate batch-results popup and its results command while preserving profile imports and applicant log status.

## MPlusLogs 0.7.1

- Fix compact layouts for unresolved group characters, including load actions, empty-state messages and realm choices.

## MPlusLogs 0.7.0

- Redesign the profile header and footer, add an Original layout preset, and fit dungeon columns to their content.
- Add editable percentile palette colors, improve appearance search, and use 90 percent background opacity by default.
- Track specialization discovery, distinguish loaded and missing profiles, and preserve the selected specialization across loads.
- Load ranking display metadata in the first single or group exchange to avoid an unnecessary refresh warning.
- Keep dungeon icons aligned with their column when table columns are reordered.

## MPlusLogs 0.6.2 / Companion 1.0.33

- Check Companion updates hourly, retry failed checks and downloads after five minutes, and announce new versions before download completes.
- Remind about pending updates, recover interrupted transfers and missing installers, and save safe update-check diagnostics.
- Recommend the current published Companion version in the addon.

## MPlusLogs 0.6.1

- Fix missing background and stale table decorations when no logs are loaded.
- Open general settings directly from the Settings button.

## MPlusLogs 0.6.0 / Companion 1.0.32

- Add live appearance editing with reusable profiles, independent styles and palettes, SharedMedia fonts, table controls, dungeon labels and import/export.
- Refine all six built-in layouts and dark palettes, use 121212FF table headers and normal key-level digits by default, and resize the window to visible content.
- Smooth editor scrolling, fix scrollbar track direction and dragging, and highlight expandable style and palette libraries with backgrounds and drawn arrows.
- Open appearance directly from the profile header and explain preview, Save and Cancel in general settings and the localized tutorial.
- Preserve Warcraft Logs result colors for stale profiles and improve failed-download feedback and retry handling without discarding cached logs.

## Companion 1.0.31

- Report actual batch results instead of claiming failed profiles are ready, while preserving usable cached profiles.
- Use short failure-specific retry delays, honor API reset times, and recover immediately after a validated sign-in.
- Classify Warcraft Logs GraphQL failures safely and isolate character-specific errors without stopping the whole batch.

## MPlusLogs 0.5.35

- Fix duplicated key-level digits by hiding the underlying number and removing its extra shadow.

## MPlusLogs 0.5.34

- Unify profile controls with a flat appearance and a larger close icon; move character lookup into a collapsible search panel while keeping log refresh and applicant invitations accessible.
- Show compact DPS/HPS values such as 295K and 1.21M in the applicant column while preserving full values in profiles and tooltips.

## Companion 1.0.30

- Fix realm resolution for apostrophe and Unicode typography variants, including EU Cho'gall and Ner'zhul, while preserving ambiguity checks.
- Replace stale log-ready notifications on each request, identify the character or group, and visibly signal every new reply even with sound disabled.

## Companion 1.0.29

- Fix realm resolution for apostrophe and Unicode typography variants, including EU Cho'gall and Ner'zhul, while preserving ambiguity checks.

## MPlusLogs 0.5.33 / Companion 1.0.28

- Improve profile table readability with larger dungeon names, aligned numbers, sortable columns and the original grid appearance.
- Match Warcraft Logs rank percentile colors and metric-specific low-sample annotations.
- Refresh missing display details from the Companion cache without waiting for the manual refresh cooldown.
- Close the log download dialog when its profile window is closed.

## MPlusLogs 0.5.32

- Add a nine-step localized guide with contextual help for profiles, log downloads and LFG applicants.
- Let users hide tutorial help outside settings, including an optional choice when finishing the guide.
- Keep first-use Companion setup guidance inside the download dialog and add /mpl testintro for previewing it.
- Require addon publication to both CurseForge and Wago.

## MPlusLogs 0.5.31 / Companion 1.0.27

- Render Cyrillic character and realm names correctly in Latin-language log windows and player tabs.
- Refresh visible group profiles after roster changes and recover already imported logs from cache before starting another download.
- Hide role scores with no logs and exclude confirmed empty characters when resolving unknown realms for keys above +10.
- Show Ctrl+V guidance while waiting for a Companion reply and recommend Companion 1.0.27.

## MPlusLogs 0.5.30 / Companion 1.0.26

- Add a compact Settings button to the log window with a saved option to hide it.
- Recommend Companion 1.0.26 once per version after a valid reply, with readable text and a Ctrl+C action to open its update settings.
- Resolve same-name candidates by completed-key proximity first, then by the role holding a majority of dungeon points.
- Always show Companion update cards and install the verified update when clicked; show check results and installation actions in the Settings button.
- Enable popup notifications once for existing users and add an enabled-by-default installer preference while respecting later choices.
- Release closed test windows on the UI thread to keep Windows validation stable.

## Companion 1.0.25

- Show update notifications regardless of the popup preference and install the verified update when its card is clicked.
- Show update checks and results in the Settings button, and let the same button install an available update.
- Enable popup notifications once for existing users and add an enabled-by-default notification checkbox to the installer while preserving later user choices.

## Companion 1.0.24

- Add branded popup notifications that stay visible over the game without taking focus, with a separate toggle and notification preview.
- Replace the Windows readiness sound with a short, softer custom chime and add a sound preview in Settings.

## Companion 1.0.23

- Add real WCL setup screenshots with red highlights for client fields and Client ID, and clarify that Public Client must be enabled.
- Fit personal API setup steps without scrollbars and place shared and personal API buttons on the same row.

## MPlusLogs 0.5.29 / Companion 1.0.22

- **A major performance update for both MPlusLogs Companion and the addon, especially when loading logs for large applicant lists.**
- **Faster Companion:** character profiles load in parallel, ready group members start loading immediately, and concurrency adapts to your PC, connection and available Warcraft Logs quota.
- **Faster addon:** large clipboard replies use a lighter paste and import path, with fewer repeated text copies and shorter protocol lines to reduce processing overhead.
- **Less wasted work:** reuse valid cached profiles, resume interrupted realm searches and fetch the metrics you actually need. Additional DPS/HPS data loads when requested.
- **More reliable group logs:** keep same-name characters on different realms separate, preserve requested roles and specializations, and prevent renamed or transferred characters from appearing under the wrong identity.
- **More accurate statistics:** correct all-specs score totals and the key level/time associated with score runs while preserving Warcraft Logs data precision.
- **Stronger recovery:** fix crashes and stuck states caused by interrupted network replies, malformed data, locked result files, failed settings operations and damaged portable updates. Improve sign-in recovery and credential handling.
- **Thoroughly checked:** fix 21 confirmed issues and add 31 regression tests. The full 621-test suite completes without failures, with one optional Archon database check skipped. Both the installer and portable Companion builds pass their built-in checks.
- **Update both components** to get the complete performance and reliability improvements: MPlusLogs 0.5.29 and Companion 1.0.22.

## MPlusLogs 0.5.28 / Companion 1.0.21

- Load Mythic+ logs for members of listed groups, resolve missing realms through the Warcraft Logs API, and offer realm selection for ambiguous matches.
- Show loading stages and character or specialization progress in Companion.
- Preserve existing log-loading workflows when updating only the addon or Companion; use the leader profile when an older Companion does not support group discovery.
- Allow manual profile refresh after five minutes instead of incorrectly blocking it for an hour.
- Prevent crashes from incomplete realm identities, malformed Warcraft Logs or OAuth replies, and damaged cache or settings data; keep valid preferences and usable cached profiles.
- Keep batch imports usable when one character returns a long Unicode error, and negotiate structured error codes without changing legacy replies.
- Automatically clean old profile and search caches while preserving recent entries, settings, credentials and API budget state.
- Remove the Pause / Resume command from the Companion tray menu.

## Release tooling

- Add 48 offline end-to-end clipboard scenarios for repeated specialization ranks across single and group DPS/HPS imports, including older Companion replies.
- Document the profile import incident, its originating assumption, verification gaps and prevention measures; shipped component versions are unchanged.

## MPlusLogs 0.5.27 / Companion 1.0.20

- Handle duplicate Warcraft Logs specialization ranks without rejecting valid dungeon profiles; merge identical ranks and omit conflicting positions.
- Accept duplicate specialization rank rows from older Companion versions while preserving dungeon logs.

## Companion 1.0.19

- Fix installer updates blocked by the windowless Retail autostart watcher; allow forced closure only for processes holding this installation's Companion executable.

## MPlusLogs 0.5.26 / Companion 1.0.18

- Rewrite log-loading errors with clear recovery steps, preserve technical details, and show the remaining five-minute refresh cooldown.
- Guide first-time users through Companion setup and downloading without repeating installation prompts for previously loaded WCL profiles.
- Keep popup windows above all controls beneath them and remove the unsupported arrow glyph from selected player tabs.
- Exclude Companion replies from Windows clipboard history and cloud sync, including manually copied replies; remove only exact processed requests from clipboard history when Windows permits access.
- Use MPlusLogs Companion consistently in interface labels and update translations and clipboard privacy documentation.

## MPlusLogs 0.5.25 / Companion 1.0.17

- Show current specialization, WCL specialization ranks and dungeon score specialization icons in player profiles.
- Add dungeon-specific WCL links and BlizzMove profile window scaling support.
- Keep result colors for stale profiles and show a separate warning with the last download date; improve player tabs and download error messages.
- Respect the five-minute profile refresh interval in the addon and refresh only eligible group profiles.
- Explain primary statistic choices in settings and update interface translations.
- Organize Companion settings, fix dark-theme control colors and restrict no-WCL diagnostics to development launches.

## MPlusLogs 0.5.24

- Add All Specs to the profile selector and use it by default, preserving explicit specialization choices.
- Keep the aggregate Warcraft Logs profile selected after loading specialization history.

## Release tooling

- Update the bilingual CurseForge description with portable downloads, Companion updates, installation folders and manual log refresh timing.

## Companion 1.0.16

- Refresh explicitly requested M+ profiles from Warcraft Logs after a five-minute per-profile cache interval; retain cached data and its original date on API failures.
- Refresh the currently selected party specialization, preserve pending requests when no download is needed, and offer targeted loading of additional specializations.
- Match all seven Warcraft Logs percentile colors, including gold for 100.
- Publish a portable ZIP alongside the recommended installer, with separate verified ZIP updates, canonical Windows path handling, runtime self-tests and rollback; document both downloads in English and Russian.

## MPlusLogs 0.5.23 / Companion 1.0.15

- Refresh explicitly requested M+ profiles from Warcraft Logs after a five-minute per-profile cache interval; retain cached data and its original date on API failures.
- Refresh the currently selected party specialization, preserve pending requests when no download is needed, and offer targeted loading of additional specializations.
- Match all seven Warcraft Logs percentile colors, including gold for 100.
- Publish a portable ZIP alongside the recommended installer, with separate verified ZIP updates, runtime self-tests and rollback; document both downloads in English and Russian.

## Companion 1.0.14

- Allow installing and running Companion directly in Interface\AddOns or a separate folder alongside addons; protect individual addon folders from Companion file locks.

## Companion 1.0.13

- Allow choosing a new Companion installation folder when reinstalling, including when addon updates removed the previous installation but left its Windows registration.

## MPlusLogs 0.5.22

- Prefix dungeon-specific tooltip rows with bracketed dungeon abbreviations and remove the source/date row.
- Open all party profiles from a party member menu while keeping the clicked member selected.
- Preserve the full party when loading logs from player tabs or stale-data notices.
- Add a Main specialization setting: current group/applicant specialization by default, or saved WCL history.

## Companion 1.0.12

- Treat empty Warcraft Logs throughput arrays as absent measurements instead of rejecting the response format.
- Show the normal no-public-logs state for leaderboard-only results and preserve available DPS or HPS when the other metric is absent.

## MPlusLogs 0.5.21

- Keep Mythic+ logs always enabled in M+ groups and add independent opt-in settings for raids, PvP, and all other groups.
- Group the content visibility checkboxes in a separate section at the bottom of addon settings and apply them to log columns, tooltips, menus, and batch downloads.

## MPlusLogs 0.5.20

- Disable Load all logs for raid listings and recheck the listing before starting a batch request.

## Companion 1.0.11

- Remove the local combat history preview and analysis from Companion.
- Link directly to the current Companion installer in download instructions.

## MPlusLogs 0.5.19

- Open party members' logs in tabs, including group applicants, with one batch refresh for missing or stale profiles.

## MPlusLogs 0.5.18 / Companion 1.0.10

- Compare canonical Windows executable paths when relocating Companion so startup entries and shortcuts using short names or junctions are updated correctly.

## Companion 1.0.9

- Preserve bundled realm lookup data and license notices when relocating Companion outside AddOns; verify relocation support in the frozen build.

## Companion 1.0.8

- Prevent Companion installation inside WoW AddOns, including linked folders.
- Offer safe relocation of portable Companion copies from AddOns, preserving login, settings, startup entries and shortcuts while releasing old executable locks.

## MPlusLogs 0.5.17

- Add current-dungeon numeric DPS/HPS, Median and Best choices to the primary statistic setting for applicant rows, profile summaries and tooltips, honoring the healer HPS-first preference and keeping missing dungeon data unavailable.

## MPlusLogs 0.5.16 / Companion 1.0.7

- Load separate Warcraft Logs specialization profiles and show only logged specializations in the selector; hide the dropdown when only one is available.
- Show normal empty profile states for hidden or absent logs, preserve confirmed privacy status, and distinguish delayed requests from unavailable logs.
- Add local combat-log history with per-run party utility counters and Companion-to-addon history import.
- Improve Companion table and theme styling and verify installer updates before reporting success.

## MPlusLogs 0.5.15

- Declare compatibility with WoW 12.1.5 while retaining support for 12.0.7 and 12.1.0.

## MPlusLogs 0.5.14

- Remove the unconditional Companion update prompt and misleading receive-response button.
- Select the full clipboard request for Ctrl+C and Ctrl+V, and require Ctrl+C before advancing the copy step.

## MPlusLogs 0.5.13 / Companion 1.0.6

- Reuse the same account-isolated profile cache after OAuth token refreshes and signing back into Warcraft Logs.
- Show logs for the selected group dungeon and preserve separate specialization profiles with automatic and manual selection.

## Release tooling

- Record the submitted SignPath Foundation application while accurately marking current downloads as unsigned pending review.

## MPlusLogs 0.5.12 / Companion 1.0.5

- License MPlusLogs and Companion under MIT and document the planned code signing policy and network privacy behavior.

## Companion 1.0.5

- Remove the optional hosted profile server, Docker deployment files and service login; Companion connects directly to WCL with personal or shared API clients.

## Companion 1.0.5

- Hide the Back button on the first personal API setup step and retain navigation on subsequent steps.

## Companion 1.0.5

- Fix unreadable personal API setup fields and blank white scrolling areas in dark theme.
- Publish only the Companion installer in user-facing releases and keep update metadata in the service channel.

## MPlusLogs 0.5.12 / Companion 1.0.5

- Add an illustrated three-step personal WCL API setup and migration prompt for shared-client users.
- Show each selected WCL client's quota reset countdown and recommend personal API when the shared allowance is exhausted.

## Companion 1.0.4

- Fix installer startup with existing Windows or WoW Retail autostart settings by reading the selected directory before the app constant is initialized.

## Companion 1.0.3

- Limit each verified account to a configurable share of the shared WCL point budget, in addition to hourly and daily profile-load limits.
- Close failed upstream HTTP responses promptly and include the reported retry delay in rate-limit messages.

## Companion 1.0.2

- Reuse dual DPS/HPS profiles across roles for 24 hours and cache valid missing-log responses for six hours.
- Persist API budgets and refresh cooldowns across restarts, pace upstream requests and stop batches after rate-limit failures while preserving dated cached data.
- Add an optional Docker public-profile service with verified-account quotas, a shared cache, deduplicated requests, a fair queue and HTTPS deployment configuration.
- Verify installer exit status and the installed Companion version, preserve installation diagnostics and prevent automatic retries of failed updates.

## Companion 1.0.1

- Show the installed Companion version explicitly in the main window and settings, translated into the selected interface language.

## Companion 1.0.0

- Start the independent Companion 1.x version series and publish only components whose shipped files changed; Companion-only releases no longer update the addon or CurseForge.
- Keep release notes focused on changes and remove the repeated Companion installation boilerplate.

## 0.5.11

- Release Companion independently with background update checks, verified downloads and one-click install and restart while preserving login and startup preferences.
- Show a one-time Companion updater installation notice in the addon and support capability checks without disrupting compatible older Companions.

## 0.5.10

- Show an explicit three-way Companion startup choice in setup and settings
- Handle WCL throughput response variants and show actionable log-loading error guidance

## 0.5.9

- Clearly require MPlusLogs Companion for online log loading

## 0.5.8

- Show the MPlusLogs logo in the WoW addon list.

## 0.5.7

- Redesign the full profile table to match Warcraft Logs with score summary, grouped columns, dungeon icons and DPS/HPS tabs.
- Preserve applicant context when switching metrics and show dashes for unavailable metric-specific time and rank fields.

## 0.5.6

- Keep publishing metadata outside WoW, reject development files in addon archives, and support Windows short-path aliases in release checks.

## 0.5.5

- Keep local publishing Git metadata and source snapshots outside the WoW installation to avoid Battle.net permission-repair loops.
- Reject hidden Git metadata and development folders in addon release archives and CurseForge uploads.

## 0.5.4

- Add native WoW addon settings for healer HPS priority, Best avg or Median priority, log freshness, tooltips and stale-log alerts.
- Apply saved display preferences immediately to applicant rows, profiles and tooltips without reloading log data.

## 0.5.3

- Show DPS first for all roles, including healers, in applicant rows, profiles and tooltips; keep HPS as the secondary metric.
- Refresh legacy HPS-only profiles during batch loading when DPS data is missing.

## 0.5.2

- Add Companion translations for all WoW client languages with a saved language selector and Windows language detection.
- Enable the ready-reply sound by default for new settings while preserving saved sound preferences.

## 0.5.1

- Batch loading skips profiles updated within the last 24 hours; 30 fresh applicants plus 5 new applicants now requests only the 5 new profiles.
- Disable batch loading when every candidate has fresh data, while keeping individual manual refresh available.
- Automatically build and publish addon and Windows Companion updates to GitHub and CurseForge with versioned changelogs.

## 0.5.0

- First public release: Mythic+ Warcraft Logs profiles, recruitment tooltips, batch loading and eleven addon locales.
- Windows Companion installer and portable ZIP with browser sign-in, tray and optional startup.
