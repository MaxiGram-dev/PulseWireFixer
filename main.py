import configparser
import os
import os

if "LD_LIBRARY_PATH_ORIG" in os.environ:
    os.environ["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH_ORIG"]
else:
    os.environ.pop("LD_LIBRARY_PATH", None)

import re
import subprocess
import sys

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QMessageBox, QLineEdit,
)

BASIS_OPTIES = [
    "--socket=pulseaudio",
    "--filesystem=xdg-run/pipewire-0",
]

PROFIELEN = [
    ([r"openjdk", r"\bjava\b"],
     ["--env=ALSOFT_DRIVERS=pulse"]),
    ([r"\bwine", r"\bgame", r"\bsdl", r"\bproton", r"\bemu"],
     ["--env=SDL_AUDIODRIVER=pulseaudio"]),
    ([r"audiovideo", r"recorder", r"\bjack\b", r"\balsa\b"],
     ["--env=PIPEWIRE_ALSA=1"]),
    ([r"electron", r"chromium", r"webengine", r"webkit"],
     ["--talk-name=org.freedesktop.portal.Desktop"]),
]

DESKTOP_MAPPEN = [
    os.path.expanduser("~/.local/share/flatpak/exports/share/applications"),
    "/var/lib/flatpak/exports/share/applications",
]


def run(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        return False, f"Command not found: {cmd[0]}"
    return result.returncode == 0, result.stderr.strip()


OVERRIDE_MAP = os.path.expanduser("~/.local/share/flatpak/overrides")


def verwijder_audio_overrides(app_id):
    pad = os.path.join(OVERRIDE_MAP, app_id)
    if not os.path.exists(pad):
        return False

    cp = configparser.ConfigParser(delimiters=("=",), interpolation=None)
    cp.optionxform = str
    cp.read(pad)
    veranderd = False

    def haal_uit_lijst(sectie, sleutel, waarden):
        nonlocal veranderd
        if not cp.has_option(sectie, sleutel):
            return
        items = [i for i in cp.get(sectie, sleutel).split(";") if i]
        nieuw = [i for i in items if i not in waarden]
        if nieuw != items:
            veranderd = True
            if nieuw:
                cp.set(sectie, sleutel, ";".join(nieuw) + ";")
            else:
                cp.remove_option(sectie, sleutel)

    haal_uit_lijst("Context", "sockets", {"pulseaudio"})
    haal_uit_lijst("Context", "filesystems", {"xdg-run/pipewire-0"})

    def haal_optie_weg(sectie, sleutel):
        nonlocal veranderd
        if cp.has_section(sectie) and cp.remove_option(sectie, sleutel):
            veranderd = True

    for var in ("ALSOFT_DRIVERS", "SDL_AUDIODRIVER", "PIPEWIRE_ALSA"):
        haal_optie_weg("Environment", var)
    haal_optie_weg("Session Bus Policy", "org.freedesktop.portal.Desktop")

    for sectie in cp.sections():
        if not cp.items(sectie):
            cp.remove_section(sectie)

    if not cp.sections():
        os.remove(pad)
    elif veranderd:
        with open(pad, "w") as f:
            cp.write(f, space_around_delimiters=False)
    return veranderd


def get_app_info(app_id):
    info = ""
    result = subprocess.run(
        ["flatpak", "info", "--show-metadata", app_id],
        capture_output=True, text=True,
    )
    info += result.stdout.lower()

    for map_pad in DESKTOP_MAPPEN:
        pad = os.path.join(map_pad, f"{app_id}.desktop")
        if os.path.exists(pad):
            with open(pad, errors="ignore") as f:
                info += f.read().lower()
    return info


def kies_opties(info):
    for patronen, opties in PROFIELEN:
        if any(re.search(p, info) for p in patronen):
            return opties
    return []


def get_flatpak_apps():
    result = subprocess.run(
        ["flatpak", "list", "--app", "--columns=name,application"],
        capture_output=True, text=True, check=True,
    )
    apps = []
    for regel in result.stdout.splitlines():
        delen = regel.split("\t")
        if len(delen) >= 2:
            apps.append((delen[0], delen[1]))
    return sorted(apps, key=lambda a: a[0].lower())


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PulseWireFixer")
        self.resize(620, 500)
        self.rijen = []

        layout = QVBoxLayout(self)

        restart_btn = QPushButton("Restart PipeWire (System Audio Fix)")
        restart_btn.clicked.connect(self.restart_pipewire)
        layout.addWidget(restart_btn)

        self.zoek = QLineEdit()
        self.zoek.setPlaceholderText("Search for an app...")
        self.zoek.textChanged.connect(self.filter_apps)
        layout.addWidget(self.zoek)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        lijst_widget = QWidget()
        self.lijst_layout = QVBoxLayout(lijst_widget)
        scroll.setWidget(lijst_widget)
        layout.addWidget(scroll)

        self.laad_apps()

    def laad_apps(self):
        try:
            apps = get_flatpak_apps()
        except (FileNotFoundError, subprocess.CalledProcessError):
            self.lijst_layout.addWidget(
                QLabel("Flatpak not found or could not list the apps.")
            )
            return

        if not apps:
            self.lijst_layout.addWidget(QLabel("No Flatpak apps found."))

        for naam, app_id in apps:
            rij_widget = QWidget()
            rij = QHBoxLayout(rij_widget)
            rij.setContentsMargins(0, 0, 0, 0)
            rij.addWidget(QLabel(f"<b>{naam}</b> ({app_id})"), stretch=1)

            fix_btn = QPushButton("Fix Audio")
            fix_btn.clicked.connect(lambda checked=False, a=app_id: self.fix_audio(a))
            rij.addWidget(fix_btn)

            reset_btn = QPushButton("Reset")
            reset_btn.clicked.connect(lambda checked=False, a=app_id: self.reset_audio(a))
            rij.addWidget(reset_btn)

            self.lijst_layout.addWidget(rij_widget)
            self.rijen.append((naam.lower(), app_id.lower(), rij_widget))

        self.lijst_layout.addStretch()

    def filter_apps(self, tekst):
        tekst = tekst.lower()
        for naam, app_id, widget in self.rijen:
            widget.setVisible(tekst in naam or tekst in app_id)

    def fix_audio(self, app_id):
        info = get_app_info(app_id)
        opties = BASIS_OPTIES + kies_opties(info)
        ok, fout = run(["flatpak", "override", "--user", *opties, app_id])
        if not ok:
            QMessageBox.warning(self, "PulseWireFixer", f"Failed for {app_id}:\n{fout}")
            return
        run(["flatpak", "kill", app_id])
        QMessageBox.information(
            self, "PulseWireFixer",
            f"Audio fixed for {app_id}!\nPlease restart the app.",
        )

    def reset_audio(self, app_id):
        try:
            veranderd = verwijder_audio_overrides(app_id)
        except (OSError, configparser.Error) as e:
            QMessageBox.warning(self, "PulseWireFixer", f"Failed:\n{e}")
            return
        if veranderd:
            QMessageBox.information(
                self, "PulseWireFixer",
                f"PulseWireFixer audio settings removed for {app_id}.\n"
                "Other settings were not touched.",
            )
        else:
            QMessageBox.information(
                self, "PulseWireFixer",
                f"No PulseWireFixer settings found for {app_id}.",
            )

    def restart_pipewire(self):
        ok, fout = run(["systemctl", "--user", "restart",
                        "pipewire", "pipewire-pulse", "wireplumber"])
        if ok:
            QMessageBox.information(self, "PulseWireFixer", "PipeWire & WirePlumber restarted!")
        else:
            QMessageBox.warning(self, "PulseWireFixer", f"Failed:\n{fout}")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
