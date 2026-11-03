## MPlusLogs 0.9.0 / Companion 1.1.0

- Prefer public season logs with a matching main WCL role over empty-season realm candidates, including searches without a listing key level.
- Parse compact and timed key titles such as ARAK+21 and +21++ push; reset failed download status on Ctrl+C and highlight receipt on Ctrl+V.
- Append actual WCL response failures to a rotating local journal; exclude network failures, timeouts, quota exhaustion, hidden or missing profiles, cached failures and propagated batch errors.
- Add /mpl errors to copy up to 20 recent journal records without WCL sign-in; retain exports for manual copying when the clipboard changes or is busy.
- Make /mpl results print usage guidance instead of searching for a character named results; recommend Companion 1.1.0.
- Offer shared API sign-in first and keep personal API optional; raise the shared local rolling-hour guard from 120 to 1000 requests while retaining the personal guard of 3600.
- Update the project description and publish the Russian changelog in CHANGELOG.ru.md.
