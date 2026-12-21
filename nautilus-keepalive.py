# nautilus-keepalive
#
# Keeps Nautilus (GNOME Files) running in the background, so that the
# GNOME file chooser portal (Open/Save dialogs) and the Files app open
# without a cold start.
#
# Nautilus quits about 30 seconds after its last window closes. This
# extension takes a permanent hold on the Nautilus GApplication, so it
# stays running once started.
#
# The hold is only taken in a GNOME session. On other desktops (niri,
# Sway, KDE, ...) Nautilus keeps its normal behavior and quits when idle.
#
# Install to: ~/.local/share/nautilus-python/extensions/nautilus-keepalive.py

import os

from gi.repository import GObject, GLib, Gio, Nautilus


def _is_gnome():
    # XDG_CURRENT_DESKTOP is a colon-separated list, e.g. "GNOME" or
    # "ubuntu:GNOME".
    desktops = os.environ.get("XDG_CURRENT_DESKTOP", "").split(":")
    return "GNOME" in desktops


def _hold():
    app = Gio.Application.get_default()
    if app is None:
        return True  # app not ready yet, try again
    app.hold()
    print("keepalive: hold acquired", flush=True)
    return False


if _is_gnome():
    GLib.idle_add(_hold)
else:
    print("keepalive: not a GNOME session, no hold taken", flush=True)


class KeepAlive(GObject.GObject, Nautilus.MenuProvider):
    # Nautilus only loads Python extensions that implement one of its
    # provider interfaces, so this empty provider is needed.

    def get_file_items(self, files):
        return []

    def get_background_items(self, folder):
        return []
