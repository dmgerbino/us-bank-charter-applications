# U.S. Bank Charter Applications

Live site: https://dmgerbino.github.io/us-bank-charter-applications/

Every new U.S. bank, national trust bank, industrial loan company (ILC) and credit union charter
filing from 2025 on, with its status, its regulator and a report on each applicant worth one.
It is the "births" side of the U.S. Bank Failures and U.S. Credit Union Failures sites.
Research and design by [@dmgerbino](https://x.com/dmgerbino). Not investment advice.

## What is in the repo

| Path | What it is |
| --- | --- |
| `index.html` | Home page: counts, latest reports, quarterly OCC chart, latest filings, filterable list. The latest reports box is built from `reports.json` (newest `added` first); the rest loads `data/applications.json` in the browser. |
| `charter-types/index.html` | Plain-language guide to each charter type, with pros and cons. |
| `<year>/<slug>/index.html` | One applicant report, written by hand (for example `2026/dave-bank-na/`). |
| `<year>/<slug>/og.json` | The figures on that report's share card. |
| `data/applications.json` | **The full list of filings. This is the source of truth.** The weekly check compares against it. |
| `data/applications.csv` | The same list as CSV, made from the JSON. |
| `reports.json` | The published applicant reports. |
| `data/changes.json` | The public log of every change to the site, newest first. It builds `changes/index.html`. |
| `changes/index.html` | The Changes page, linked from every page's footer. |
| `og.png`, `charter-types/og.png`, `changes/og.png`, `<year>/<slug>/og.png` | 1200 x 630 share cards. |
| `assets/site.css` | Shared styles (light and dark follow the reader's system setting). |
| `scripts/` | Build, share card and check scripts (below). |

The live data file is at
https://dmgerbino.github.io/us-bank-charter-applications/data/applications.json

### Fields in `data/applications.json`

Each entry in `applications` is one filing:

- `id`: the regulator's control number (for example `OCC-2026-348379`), or a made-up stable id such as `UT-2026-<name>` when the regulator publishes none.
- `institution`, `parent`, `state`, `city`.
- `charter_type`: one of National bank, National trust bank, State bank, ILC, Federal credit union, State credit union, Wyoming SPDI, Stablecoin issuer.
- `regulators`, `track` (Full service, Trust, ILC, Credit union).
- `date_filed`, `status_date`: `YYYY-MM-DD`, or empty when not published.
- `status`: Pending, Approved, Opened, Denied, Withdrawn or Deleted (the OCC's own word for a filing it removed).
- `source`, `source_url`, `source_type` (`primary` for a regulator's own list, `press` for a news report).
- `type_basis`: how the charter type was decided. `note`: anything a reader should know.
- `report`: the report folder, such as `2026/dave-bank-na/`, or empty.
- `existing_charter` (optional): `true` for an existing bank that is changing its business, owner or name rather than applying for a new charter (for example The First National Bank in Cooper). The list labels it "existing bank, not a new charter".

The top-level `updated` date drives the "updated" line and the footer on the home page and guide.

## How to add a new applicant report

1. **Add or update the filing.** In `data/applications.json`, find the row by `id` (or add one with every field above) and set `updated` at the top to today.
2. **Make the folder.** Copy `2026/dave-bank-na/` to `<year filed>/<slug>/`, where the slug is the institution's name in lower case with hyphens (`acme-bank-na`). Delete the copied `og.png`.
3. **Write the report** in `<year>/<slug>/index.html`. Keep the same sections, in this order:
   - Hero: the headline, one-sentence lede and four key figures.
   - Where the application stands: the timeline of steps and the comment deadline.
   - What the company does, and its financials from its latest filing.
   - The capital plan and the proposed bank's business plan.
   - Leadership, risks and open questions, and what to watch next.
   - Sources, each with the date it was read.

   Update the `<title>`, description, `og:url`, `og:image`, `twitter:image` and canonical link in the head so they point at the new folder. Links back to the site use `../../`.
4. **Fill in the share card** in `<year>/<slug>/og.json`: `kicker` (charter type), `name`, `parent` (owner and place) and four `facts` as `[label, value]` pairs.
   Every applicant report's card uses the same layout, set in `report_card()` in `scripts/og.py`: the kicker, name and owner line, a thin rule, then the four figures in a two-by-two grid without boxes, with labels as large as the grid allows. Keep labels short (about 20 characters) so they stay large.
5. **Link it.** In `data/applications.json`, set that filing's `report` to `<year>/<slug>/`. Add an entry to `reports.json` with `slug`, `year`, `id`, `institution`, `filed`, `added` and `updated`. `added` is the day the report goes live; the home page's Latest reports box shows the three newest by that date, with the headline from the report's `<h1>`, when you run `build_site.py`.
6. **Build and check:**

   ```
   python3 scripts/build_site.py      # home page and guide
   python3 scripts/export_csv.py      # data/applications.csv
   python3 scripts/og.py <year>/<slug>  # the new share card (no argument redoes every card)
   python3 scripts/check.py           # fields, links and share cards
   ```

7. **Log the change** in `data/changes.json` (see "Logging every change" below), then run `python3 scripts/build_site.py` and `python3 scripts/og.py` again.
8. **Review before publishing.** Look at the page at phone width (about 380 px) in light and dark mode, then commit and push to `main`. GitHub Pages publishes from `main` at the root.

If the home page headline or lede (the "58 new national charter filings" sentence in `scripts/build_site.py`) no longer matches the data, update it in the same change.

## Logging every change

Every push that changes what a reader sees gets a line on the Changes page, however small: a new report, a data update, a fix, a wording change, a color or typography change.

1. Add an entry at the **top** of `changes` in `data/changes.json`:

   ```json
   {"date": "2026-12-22", "kind": "Data", "text": "Added two new OCC trust bank filings and updated Dave Bank's status."}
   ```

   - `date`: the day the change goes live in Eastern time (America/New_York), `YYYY-MM-DD`.
   - `kind`: Added, Changed, Fixed, Data, Design or Removed.
   - `text`: one plain sentence saying what changed, written for a reader, not a developer.
2. Run `python3 scripts/build_site.py` (rebuilds `changes/index.html`) and `python3 scripts/og.py` (refreshes the Changes share card).
3. `python3 scripts/check.py` fails if an entry is missing a field or the list isn't newest first.

The footer link to the Changes page comes from `foot()` in `scripts/build_site.py`. A hand-written report page carries the same footer, so copy it from an existing report.

## Share cards for X

On every card the smallest text is as large as the layout allows, because LinkedIn shows the image small. `og.py` sizes the footer row and the report card's labels to fit the space.

Cards are black, set in Inter, 1200 x 630. **The bottom 96 px stay empty**, because X lays the site's address over the bottom of a large image card. `scripts/og.py` refuses to draw there, and `scripts/check.py` fails if anything appears there.
When a card's layout changes, bump `CARD_VERSION` in both `scripts/og.py` and `scripts/build_site.py`, so the `?v=` on `og:image` changes and X fetches the new card.

`scripts/og.py` needs `cairosvg` (`python3 -m pip install cairosvg`), Pillow and the Inter font.

## Sources

- OCC Corporate Applications Search (new charter filings) and the OCC's pending digital-asset applications page.
- FDIC summary of new deposit insurance applications.
- NCUA press releases on new federal credit union charters.
- Utah DFI, California DFPI, Nevada (press reports only) and the Wyoming Division of Banking.

Each row carries its own source link and the date of its last status.
