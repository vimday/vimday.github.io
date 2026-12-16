# AlphaWink

AlphaWink publishes research reports, short notes, product architecture, and an engineering
profile on About. English pages live at the site root and Simplified Chinese pages under
`/zh/`.

Add notes to `opportunities.json`. Each entry has a stable `id` for links, a
`date` (YYYY-MM-DD), a `category` (`markets`, `data`, or `tools`), an HTTPS
`source`, and `en` and `zh` objects with `title`, `summary`, and `risk`.
Notes appear newest first. Include a primary source and what would weaken the
finding. Market mechanics and research methods appear in the research archive. Notes tagged
`data` appear under Engineering notes on About.

Page copy lives in `scripts/build.py`. After updating the copy or notes, run
`python3 scripts/build.py` and commit the generated HTML alongside its source.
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

## Homepage film

The homepages share a silent, 10-second loop of the paper sculpture. The
wide and narrow posters match the first frame of the corresponding video.
The full film loads on demand. Alpha Movie produced two languages and two
aspect ratios on one 720-frame timeline, with original piano and strings.
The two trading examples use illustrative data.

Keep the four 30-second MP4 files and the posters in `assets/film/`. The
`seek-en.webp` and `seek-zh.webp` strips contain one 160 × 90 landscape
thumbnail per second, stacked vertically. If the edit changes, also update
the chapter positions, transcripts, duration and VideoObject in
`scripts/build.py`. Rebuild after replacing a cut so its cache key changes.
Keep production sources, audio stems and offline review pages out of the site.

Check playback, seeking and chapter links in both languages at phone and
desktop sizes. With reduced motion or data saving enabled, the cover stays
still until the visitor chooses to play it. Without JavaScript the film
link opens the landscape MP4 directly.

Each research report uses a matching 880 × 580 cover in
`assets/prints/<id>.webp` on the homepage, in the archive and above the article.
