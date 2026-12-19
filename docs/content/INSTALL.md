# Retro install guide

## Raspberry Pi

Use NTSC or PAL composite for a Pi 4 connected to a CRT, or HDMI Auto for Pi 5. Download the matching [Pi image](../images/index.html#pi-images).

## Handhelds

Check the [supported model list](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/HANDHELDS.md). If an image is split into parts, download every numbered part, the matching parts JSON, and `join-images.py` from the same release. Keep them in one folder and follow the [image join instructions](https://github.com/TaterTotterson/Tater-Tube-Retro#if-the-image-is-split-into-parts).

## Flash an SD card

Back up the SD card before flashing. Write the complete image with Raspberry Pi Imager or balenaEtcher. For a handheld with two card slots, use TF1/INT. On first boot, the handheld prepares the card and restarts once. Then connect to Wi-Fi.

## Steam Deck and desktop Linux

Use the [Steam Deck or Linux installer](../images/index.html#steam-linux). Steam Deck users start in Desktop Mode, then find Tater Tube in the Non-Steam library in Gaming Mode. For desktop Linux, open a terminal in your downloads folder and use:

```bash
bash install-steam-deck.sh --no-add-to-steam
```

## Pair and update

Follow the [pairing instructions](../setup/index.html#pair) to share your server libraries. For normal updates, open **Settings → System → Check For Updates**. Check the [upstream installation guide](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/INSTALL.md) for display and device details.
