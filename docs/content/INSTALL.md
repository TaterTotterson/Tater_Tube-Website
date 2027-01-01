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

## Original Xbox and Xbox 360

Download the complete [console ZIP](../images/index.html#xbox-consoles). Copy the app folder to your console’s apps drive and launch its XBE or XEX. The [original Xbox guide](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/platforms/xbox/README.md#get-started) and [Xbox 360 guide](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/platforms/xbox360/README.md#get-started) cover emulators, games, and optional Guide features.

## Nintendo Switch

On a homebrew-enabled original Switch, Switch Lite, or Switch OLED, download the [Switch ZIP](../images/index.html#nintendo-switch) and extract it to the SD card root. Launch Retro from the homebrew menu. The complete [Switch guide](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/platforms/switch/README.md#get-started) explains game and ROM installs, optional Game Activity, Boot Logo, and Boot to Retro.

## Pair and update

Follow the [pairing instructions](../setup/index.html#pair) to share your server libraries. For normal updates, open **Settings → System → Check For Updates** on Pi, handhelds, Steam Deck, or Linux, or **Settings → Software Update** on Xbox, Xbox 360, or Switch. [Sync Offline](../setup/index.html#offline) prepares downloads for use away from your server. Check the [upstream installation guide](https://github.com/TaterTotterson/Tater-Tube-Retro/blob/main/INSTALL.md) for display and device details.
