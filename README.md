# PulseWireFixer (v0.2 Beta)

A lightweight, native KDE/Qt6 tool for Linux that fixes common Flatpak audio, microphone, and PipeWire/PulseAudio sandbox issues with a single click.

## What it fixes
- **Automatic App Detection:** Scans installed Flatpak apps and detects Java/OpenAL, Wine/Proton/SDL games, Audio/Video studio tools, and Electron/WebEngine browsers.
- **One-Click Audio Fix:** Applies the required PipeWire, PulseAudio, portal, and audio driver overrides, then closes the app so the changes take effect.
- **Easy Reset:** Removes only the audio settings added by PulseWireFixer with one click. Your other Flatpak overrides stay untouched.
- **System Audio Restart:** Restart `pipewire`, `pipewire-pulse`, and `wireplumber` directly from the UI.

## Note (v0.2 Beta)
This is an early `v0.2` release focused on **Flatpak sandbox permissions, audio driver routing, and PipeWire/WirePlumber services**. It does not fix hardware/kernel driver bugs or muted system output devices. Found a bug or an app that isn't detected properly? Feel free to open an Issue!
