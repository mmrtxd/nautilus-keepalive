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
# Install to: ~/.local/share/nautilus-python/extensions/keepalive.py

from gi.repository import GObject, GLib, Gio, Nautilus


def _hold():
    app = Gio.Application.get_default()
    if app is None:
        return True  # app not ready yet, try again
    app.hold()
    print("keepalive: hold acquired", flush=True)
    return False


GLib.idle_add(_hold)


class KeepAlive(GObject.GObject, Nautilus.MenuProvider):
    # Nautilus only loads Python extensions that implement one of its
    # provider interfaces, so this empty provider is needed.

    def get_file_items(self, files):
        return []

    def get_background_items(self, folder):
        return []
