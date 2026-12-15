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

The two homepages share the Victoria Harbour loop and stills in `assets/film/`.
The loop has no audio. The full 30-second film loads when a visitor presses
play. Alpha Movie produced the English and Chinese cuts in landscape and
portrait with the same score and timing. Production sources, audio stems and
offline review pages stay outside the website repository.

Keep the dimensions of the two posters in sync with the loop encodes. When
replacing the film, update the two transcripts, the runtime and the VideoObject
in `scripts/build.py`. Rebuild, then check both languages at phone and desktop
widths. With reduced motion or data saving enabled, the still should stay in
place until the visitor chooses to play. With JavaScript disabled, the film
link opens the landscape MP4 directly.
