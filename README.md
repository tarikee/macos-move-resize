# macos-move-resize

Move and resize macOS windows from anywhere — just hold a modifier key and drag. Inspired by Linux window managers like i3, Sway, and GNOME.

## How It Works

- **Move**: Hold modifier + left-click drag anywhere on a window
- **Resize**: Hold modifier + right-click drag anywhere on a window (resizes from the nearest corner/edge based on where you click)

Default modifier key is **Option (Alt)**.

## Requirements

- macOS 12+
- Python 3.8+

## Installation

```bash
pip install pyobjc-framework-Quartz pyobjc-framework-ApplicationServices
git clone https://github.com/tarikee/macos-move-resize.git
cd macos-move-resize
pip install .
```

## Granting Accessibility Permissions

The tool needs Accessibility access to move and resize windows.

1. Run `macos-move-resize` once — it will prompt you automatically
2. Go to **System Settings → Privacy & Security → Accessibility**
3. Enable access for your terminal app (Terminal.app, iTerm2, etc.) or for `python3` directly
4. Re-run the program

## Usage

```bash
# Default: Option/Alt as modifier
macos-move-resize

# Use Command instead
macos-move-resize --modifier cmd

# Use Control
macos-move-resize --modifier ctrl
```

Hold the modifier key, then:
- **Left-click drag** anywhere on a window → moves it
- **Right-click drag** anywhere on a window → resizes it from the nearest corner/edge

## Modifier Key Recommendations

**Option (Alt)** is recommended — it has the fewest conflicts with macOS app shortcuts.

**Command** works but may interfere with Cmd+Click (multi-select, open in new tab, etc.) in some apps.

## How Resize Direction Works

The window is divided into zones. Where you click determines which corner/edge resizes:

```
┌──────────┬──────────┬──────────┐
│ top-left │   top    │ top-right│
├──────────┼──────────┼──────────┤
│   left   │  (move)  │  right   │
├──────────┼──────────┼──────────┤
│ bot-left │  bottom  │ bot-right│
└──────────┴──────────┴──────────┘
```

Clicking near the center falls back to the nearest corner.

## Running in the Background

```bash
nohup macos-move-resize --modifier alt &
```

To auto-start at login, create a launchd plist at `~/Library/LaunchAgents/com.macos-move-resize.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.macos-move-resize</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/macos-move-resize</string>
        <string>--modifier</string>
        <string>alt</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
```

Then load it:
```bash
launchctl load ~/Library/LaunchAgents/com.macos-move-resize.plist
```

## Troubleshooting

**"Failed to create event tap"**
→ Accessibility permission not granted. Follow the steps in [Granting Accessibility Permissions](#granting-accessibility-permissions).

**Window doesn't move or resize**
→ Some apps (especially Electron apps) may restrict Accessibility access. Most native macOS apps work fine.

**Modifier conflicts**
→ Try `--modifier alt` (Option key) if Command causes issues.

## License

MIT
