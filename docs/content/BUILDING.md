# Build Guide

The [Retro release page](https://github.com/TaterTotterson/Tater-Tube-Retro/releases/latest) provides Pi images, handheld images, and installers for Steam Deck and Linux.

## Website

Edit the content under `scripts/` and `docs/content/`, then rebuild:

```bash
python3 scripts/update_site.py --skip-sync
python3 -m http.server 8080 -d public_html
```

For the normal source sync, run `python3 scripts/update_site.py` without the skip flag. The site uses Tater Tube Retro’s current repository for source docs and assets.

## Retro app and images

- [Local app development and custom Pi images](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/BUILDING.md)
- [Handheld firmware build profiles](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/HANDHELDS.md#build-a-model)
- [Steam Deck and Linux release builds](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/BUILDING.md#steam-deck-and-linux-x86_64)
- [Tagged releases and OTA feeds](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/BUILDING.md#tagged-releases-and-ota-updates)

The website’s download page reads the latest published Retro release and links to the image or parts available for the selected device.
