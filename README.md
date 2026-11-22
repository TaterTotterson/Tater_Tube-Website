# Tater Tube Website

Static website for Tater Tube Server, Player, and Raspberry Pi Retro. The homepage and product pages use the shared Tater visual style, with detailed setup and reference pages kept in the field guide.

The generated site lives in `public_html`.

## Editing the site

- `scripts/site_content.py` contains the homepage, Player and Server landing pages, installation picker, and searchable Docs directory.
- `scripts/build_wiki.py` generates every page, including the shared navigation, original-logo footer, Retro pages, privacy page, and detailed Server guide.
- `public_html/assets/refresh.css` defines the shared Tater design and responsive layouts. Technical component layouts remain in `site.css`.
- `public_html/assets/site.js` handles accessible preview and installation tabs, Docs search, mobile navigation, command copying, and release downloads.

The normal Python update/build workflow is unchanged. Edit the generator or content module rather than generated HTML so later updates preserve your changes. CSS and JavaScript URLs use content hashes to refresh browser caches after a rebuild.

The site links to the current Tater Tube Player repository and platform downloads. The former Steam store promotion and Tater-Tube-Steam media-player installer links have been removed.

Nunito is self-hosted under `public_html/assets/fonts` with its OFL license. No frontend package installation or Node build is needed.

The homepage's library and channel-guide previews use the Google Play release screenshots from `Tater-Tube-Player/store/google-play/screenshots/02-library.png` and `05-tube-tv-guide.png`, encoded as lossless WebP in `public_html/assets/images`. They show the player's fictional demo collection.

## Build

```bash
python3 scripts/update_site.py
```

By default the scripts keep a local Tater Tube source checkout at:

```text
.cache/tater-tube-source
```

If the cache is missing, the script clones:

```text
https://github.com/TaterTotterson/Tater-Tube.git
```

If the cache already exists, the script fetches and resets it to the latest `main` before syncing docs and assets.

Use a local source checkout instead with:

```bash
TATER_TUBE_SOURCE_DIR=/path/to/Tater-Tube python3 scripts/update_site.py
```

Use a different source repo or branch with:

```bash
TATER_TUBE_SOURCE_REPO=https://github.com/example/Tater-Tube.git TATER_TUBE_SOURCE_REF=main python3 scripts/update_site.py
```

## Local Preview

```bash
python3 -m http.server 8080 -d public_html
```

## License and trademarks

This project is licensed under the [GNU Affero General Public License v3.0](LICENSE).

The Tater name and logo are governed by the [Tater Trademark Policy](TRADEMARKS.md).\n
