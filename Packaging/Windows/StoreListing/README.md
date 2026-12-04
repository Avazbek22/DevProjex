# Microsoft Store listing

Everything Partner Center needs for the DevProjex Store listing (product `9NDQ3NQ5M354`) in 20 languages.

## Which file to upload

| Case | Upload | How |
| --- | --- | --- |
| Only texts changed (description, short description, release notes, features, search terms) | `ImportTextOnly.csv` | Listings → Import listings → pick the single CSV file |
| Screenshots or the logo changed | the whole `ImportFolder` directory | Listings → Import listings → pick the folder |

Use `ImportTextOnly.csv` whenever images are not part of the update. It is the fast and reliable path.

## Files

| File | Purpose |
| --- | --- |
| `ImportFolder/listingData.csv` | The source of truth: all texts plus the image paths for every locale. Edit texts here first. |
| `ImportFolder/Screenshots/` | Ten localized screenshots per language (slots 1–5 GUI, 6–10 terminal). |
| `ImportFolder/StoreAssets/` | The 300×300 Store logo. |
| `ImportTextOnly.csv` | `listingData.csv` without the screenshot, logo, and promo image rows. Same header, same text rows, no path to any file. |
| `listingData-9NDQ3NQ5M354.csv` | An export downloaded from Partner Center, kept as a reference of the format the portal produces. |
| `listing.csv` | A compact summary of the listing read by `Scripts/release-all.ps1`. |
| `store-screenshots.json` | Scene declarations for the screenshot generator. |
| `SCREENSHOTS.md` | How the screenshots are generated. |
| `privacy-policy.md` | The privacy policy published for the Store. |
| `runFullTrust-justification.txt` | The answer for the `runFullTrust` capability question in a submission. |

## Known Partner Center import problems

The import page fails often, and the failures are on the portal side. What has been seen so far:

- **Image rows fail when a single CSV is uploaded.** Uploading `listingData.csv` on its own returns "The value you provided is not valid (ImportFolder/Screenshots/…)" for `DesktopScreenshot1`–`10` and `StoreLogo300x300` in every locale, because the files those rows point to were not uploaded. Text rows from the same file are accepted.
- **The folder upload is unreliable.** The folder picker can stop working in the middle of a session and stays broken until the browser is fully restarted. Another browser or a private window without extensions sometimes helps.
- **A partial CSV can clear fields.** An import that contained only the `SearchTerm` rows emptied all `Feature` rows. Always import complete groups; `ImportTextOnly.csv` carries every text row for that reason.
- **A locale can be skipped silently.** After one import the search terms of `tg-cyrl-tj` stayed unchanged although the values were within the limits. Check the result after every import and fix such a field by hand in the portal.
- **An import can fail with an empty error list.** On 4 December 2026 an import of `ImportTextOnly.csv` ended with "errors in your file" and no row, field, or code. The search terms of `ru-ru`, `de-de`, and `tg-cyrl-tj` were over the word budget as the portal counts it (see Limits), and the portal refused the same sets when they were typed by hand.

After any import, download a fresh export from Partner Center and compare it with the CSV before pressing "Submit for certification".

## Updating the texts

1. Edit `ImportFolder/listingData.csv`. Screenshot captions live there too and must stay identical in every CSV of this folder.
2. Rebuild `ImportTextOnly.csv` from it: keep the header and every row except the screenshot, logo, and promo image rows. Keep UTF-8 without BOM, CRLF line endings, and minimal quoting.
3. Run `Scripts/validate-store-listing.ps1`.
4. Import `ImportTextOnly.csv` in Partner Center and verify the result.

## Limits

| Field | Limit |
| --- | --- |
| Description | 10,000 characters |
| Short description | 1,000 characters |
| What's new | 1,500 characters |
| Features | 20 items, 200 characters each |
| Search terms | 7 items, 30 characters each, 21 words in total |
| Screenshot caption | 200 characters |

URLs and HTML are not allowed in the description.

## Search terms

- **A hyphen splits a word.** The portal counts `MCP-Server` as two words. `Scripts/validate-store-listing.ps1` splits on spaces only, so a set that passes the script at 21 words can still be refused. Count hyphenated words twice by hand.
- **No Repomix in search terms.** Certification rejected Submission 13 on 4 December 2026 under policy 10.1.3 (Search Terms) and named two keywords in all languages: `repomix` and `repomix alternative`. The description, short description, features, and release notes of the same submission also say "Repomix alternative" and were not rejected.
- **What has passed.** `ChatGPT code` and `Claude context` were search terms from March to December 2026 and every submission with them was certified. `Claude Code MCP server` and `gitingest alternative` were in the rejected submission and the report did not name them.
- **They do not affect Store search.** On 4 December 2026 the Store search returned DevProjex first for `devprojex` and not in the first 20 results for any of the seven search terms that had been live since September.
