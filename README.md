# AlphaWink

Neo’s site for AlphaWink projects, market research and engineering notes.
English pages live at the site root and Simplified Chinese pages under `/zh/`.

Add notes to `opportunities.json`. Each entry has a stable `id` for links, a
`date` (YYYY-MM-DD), a `category` (`markets`, `data`, or `tools`), an HTTPS
`source`, and `en` and `zh` objects with `title`, `summary`, and `risk`.
Notes appear newest first. Include a primary source and what would weaken the
finding. Market mechanics and research methods appear in the research archive. Notes tagged
`data` appear under Engineering notes on About.

Page copy lives in `scripts/build.py`. After updating copy, notes or assets,
rebuild and check the site offline.

```sh
python3 scripts/build.py
python3 scripts/check_site.py
```

Commit the generated HTML alongside its source. The check verifies internal
links, anchors, asset versions, sitemap entries and a single language switch
in the footer of each page. Keep section IDs identical across translations
so switching languages can preserve the current fragment.

Long-form reports use metadata in `content/research/index.json` and HTML
fragments in `content/research/<id>/en.html` and `zh.html`. Give each report
a stable ID and optionally an `updated` date for a substantive revision.
Set `featured: true` on one report to select it for the homepage.
The Privacy Policy and Terms of Service live in `content/legal/`.
The research archive lists every report. When it absorbs an older report, set `redirect.from` to the old ID
and `redirect.section` to its new heading ID. The build uses article headings of
the form `<h2 id="section-id">Heading</h2>` for the table of contents.
Put report figures in `assets/research/`, with alt text and a source or method
in the caption.
The committed charts can be regenerated with Matplotlib and
`python3 scripts/plot_research.py --cjk-font /path/to/chinese-font.ttf`.

Reports and notes are readable without JavaScript. JavaScript enables the note
filters. GitHub Pages serves the static files from `master`.

## Brand icons

The small mark uses the A and the last stroke of the W from `assets/brand.svg`.
The page, ink and accent colors come from `--paper`, `--ink` and `--spark`
in `assets/site.css`. Keep the SVG's standalone color fallbacks in sync.
After a change, run `python3 scripts/build_icons.py` with ImageMagick 7 and
then `python3 scripts/build.py` to refresh references on both language sites.

## Homepage and product examples

The build draws `assets/wink.svg` from `scripts/engraving.py`. The red pupil
and pointer response live in the homepage styles and `assets/brand.js`.
After changing the hero, run `python3 scripts/build_share.py` with the Python
Playwright package and Chrome installed, then rebuild the site. The two
1200 × 630 previews are committed so routine builds only need Python.

`scripts/examples.py` pairs each demonstration with a pinned public source.
When refreshing the fixtures, check both queue assumptions for the same
portfolio, the protocol fee and fixed snapshot for the routing study, and
all six shot boundaries at 24 fps. Update the repository counts and the
snapshot date together. Label work that is only in the studio build.

Try each option with the arrow keys and switch languages from the footer.
The selected reading should stay visible. Without JavaScript, all examples
still work through native radio buttons.

## Homepage film

Both homepages play the same 30-second English film. Alpha Movie uses one
720-frame timeline at 24 fps, with separate framing and titles for desktop
(1920 × 816) and mobile (864 × 1080). Each WebP poster matches the
first frame of the associated cut.

The AlephTX figure describes average local strategy computation time in the
[cross-venue evaluation](https://github.com/AlephTX/aleph-tx/blob/295741b34175d5d020a9c6955a7be64f81864b64/src/strategy/cross_venue.rs#L961)
and [L2 planning](https://github.com/AlephTX/aleph-tx/blob/295741b34175d5d020a9c6955a7be64f81864b64/src/strategy/relative_value/tests.rs#L809)
release benchmarks. Timing excludes network and exchange processing.
The Oasis Agent block check uses a simulated example.

Keep the two English MP4 files, posters, product plates and video thumbnail in
`assets/film/`. Rebuild after replacing assets to update the cache keys.
Update the English and Chinese transcripts and VideoObject in
`scripts/build.py` when the edit changes. Keep production sources, audio
stems, working files and offline review pages out of this repository.

The inline film loops muted. Its one control toggles playback. The transcript
includes a direct link to the film with sound. Without JavaScript the play
link opens that file. Check playback in both languages, at both sizes and
across orientation changes. Confirm that leaving the viewport pauses the film,
that a manual pause survives scrolling, and that reduced motion and data
saving keep the poster still until play is requested.

Each research report uses a matching 880 × 580 cover in
`assets/prints/<id>.webp` on the homepage, in the archive and above the article.
