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
