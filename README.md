[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
![Rank](https://make.fun/badge/news-image-20261127/xianrenge666/makefun-news-20261127/rank.svg)
![Reward](https://make.fun/badge/news-image-20261127/xianrenge666/makefun-news-20261127/reward.svg)

[Enter on make.fun](https://make.fun/bounty/news-image-20261127)





# Meridian Ledger

An original illustrated digest for Friday, 27 November 2026. The edition has 40 reports across 10 editorial regions and one global report. The news ledger retains the evidence dates, dated development, attribution, decision and links for every item.

## Render

Use Python 3.13. The renderer uses only the standard library and the bundled assets. It reads no network resources and writes only the final PNG.

    python3.13 -P -s main.py

The default destination is /output/entry.png. For a local destination on Windows PowerShell:

    $env:MAKEFUN_OUTPUT_DIR = "$PWD/preview"
    python -P -s main.py

main.py assembles the page. illustrations.py draws the 13 editorial illustrations. news.json provides the report copy, evidence, numbered locator, date exclusions and UTC timeline. The timeline identifies official releases, media reports, wire copies and events. Publication clocks are stored with explicit offsets.

## Assets

The renderer embeds glyph masks compiled from Fraunces, Source Sans 3 and IBM Plex Mono under their SIL Open Font Licenses in assets/. Those masks are bundled so the runtime does not depend on font packages or design software. The coastlines are Natural Earth 1:110m public-domain land geometry (https://www.naturalearthdata.com/about/terms-of-use/). The map uses editorial story locations, with leader lines from geographic points to nearby labels.

The optional tools/build_assets.py rebuilds the asset binaries using Pillow 12.2.0 and the pinned source files named in the script. Pillow is used only to compile glyph masks during development. The font originals are available in the Google Fonts fraunces and ibmplexmono directories and Adobe Fonts source-sans release. The map original is geojson/ne_110m_land.geojson from the natural-earth-vector repository. Every input is checked against a pinned SHA-256.

The original project source is under MIT. The font notices also apply to the derived masks.
