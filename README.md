# PulseWireFixer (v0.2 Beta)

A lightweight Linux tool that fixes common Flatpak audio and PipeWire/PulseAudio sandbox issues with a single click.

![PulseWireFixer Screenshot](PulseWireFixerScreenshot.png)

## Features

* **Automatic App Detection:** Scans installed Flatpak apps and accurately matches Java/OpenAL, Wine/Proton/SDL games, Audio/Video studio tools, and Electron/WebEngine browsers.
* **Quick Search:** Filter your Flatpak list by app name or ID.
* **One-Click Audio Fix:** Applies the required PipeWire, PulseAudio, portal, and audio driver overrides without granting unnecessary full device access (`--device=all`), then closes the app so changes take effect.
* **Safe & Easy Reset:** Removes only the audio overrides added by PulseWireFixer—leaving your other Flatpak permissions untouched.
* **System Audio Restart:** Restart `pipewire`, `pipewire-pulse`, and `wireplumber` directly from the UI.

## Download & Run

### Standalone AppImage
1. Download the latest `PulseWireFixer-v0.2-x86_64.AppImage` from the [Releases](https://github.com/MaxiGram-dev/PulseWireFixer/releases/tag/v0.2) page.
2. Make it executable (`chmod +x PulseWireFixer-v0.2-x86_64.AppImage` or via *Properties → Permissions*).
3. Double-click to run (or integrate it into your application menu with [Gear Lever](https://flathub.org/apps/it.mijorus.gearlever)).



## Note (v0.2 Beta)

This is a beta release focused on **Flatpak sandbox permissions, audio driver routing, and PipeWire/WirePlumber services**. It does not fix hardware/kernel driver bugs or muted system output devices. 

---

PulseWireFixer is licensed under the MIT License. Built with Python and PySide6 (PySide6 is licensed under LGPLv3).
