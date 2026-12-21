# nautilus-keepalive

Keeps Nautilus (GNOME Files) running in the background, so Open/Save dialogs and the Files app open instantly instead of after a cold start.

## Why

Since GNOME 47/48, the GNOME file chooser portal is provided by Nautilus. Apps that use the portal (Chrome, Flatpak apps and others) show a Nautilus-based Open/Save dialog.

Nautilus quits about 30 seconds after its last window closes. In normal use, almost every file dialog therefore starts Nautilus from scratch, which takes several seconds on some systems. Running `nautilus --gapplication-service` at login doesn't help on its own, because that also quits after about 30 seconds of inactivity.

This project consists of two parts:

- **`nautilus-keepalive.py`**: a small nautilus-python extension that takes a permanent hold on the Nautilus application, so it doesn't quit when idle.
- **`nautilus-keepalive.service`**: a systemd user service that starts Nautilus in the background at login and restarts it if it crashes.

## Other desktops

Both parts only act in a GNOME session, so they are safe to keep installed if you also log into other sessions (niri, Sway, KDE, ...):

- The service is tied to `gnome-session.target`, which only a GNOME session reaches. Other sessions also start `graphical-session.target`, so the service deliberately doesn't use that.
- The extension only takes its hold when `XDG_CURRENT_DESKTOP` contains `GNOME`. If Nautilus is started in another session, for example through D-Bus, it keeps its normal behavior and quits when idle.

## Cost

About **55 MB of RAM** while idle in the background (measured on Fedora 45, Nautilus 51.1). Usage can be higher for a while after browsing large folders.

## Requirements

- GNOME with Nautilus 43 or newer, and a systemd-managed GNOME session (`gnome-session.target`, the default since GNOME 3.34)
- nautilus-python

Fedora:

```
sudo dnf install nautilus-python
```

Debian/Ubuntu:

```
sudo apt install python3-nautilus
```

## Installation

1. Copy the extension:

   ```
   mkdir -p ~/.local/share/nautilus-python/extensions
   cp nautilus-keepalive.py ~/.local/share/nautilus-python/extensions/
   ```

2. Copy and enable the service:

   ```
   mkdir -p ~/.config/systemd/user
   cp nautilus-keepalive.service ~/.config/systemd/user/
   systemctl --user daemon-reload
   nautilus -q
   systemctl --user enable --now nautilus-keepalive.service
   ```

   `nautilus -q` quits any running Nautilus first, so the service starts it fresh with the extension loaded.

3. If you previously used an autostart entry for `nautilus --gapplication-service`, remove it, for example:

   ```
   rm ~/.config/autostart/nautilus-service.desktop
   ```

## Checking that it works

```
journalctl --user -u nautilus-keepalive.service -b | grep keepalive
```

`keepalive: hold acquired` means the extension is loaded and the hold is in place. Outside GNOME the extension logs `keepalive: not a GNOME session, no hold taken` instead.

After a few minutes of idle time, the service should still be running:

```
systemctl --user status nautilus-keepalive.service
```

## Behavior

- **Login:** started only in GNOME sessions.

- **Crash:** systemd restarts Nautilus after 3 seconds.
- **Clean exit** (e.g. `nautilus -q`): not restarted. If the service shows as inactive after a few minutes without you quitting it, the extension is probably not working.
- **Logout:** stops together with the session.

## Uninstall

```
systemctl --user disable --now nautilus-keepalive.service
rm ~/.config/systemd/user/nautilus-keepalive.service
rm ~/.local/share/nautilus-python/extensions/nautilus-keepalive.py
systemctl --user daemon-reload
nautilus -q
```

## Tested on

- Fedora 45 Workstation, GNOME 51, Nautilus 51.1

Reports from other distributions and versions are welcome.
