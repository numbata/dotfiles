# Rectangle: arrange app windows

Rectangle moves and resizes whole macOS windows. Use it to put WezTerm beside a
browser, VS Code, or Arduino IDE. WezTerm’s own shortcuts arrange panes inside
its window.

Rectangle was already in this repository’s Brewfile before the M4 bootstrap
update. It is now part of the optional `personalApps` selection, which defaults
to false. These dotfiles do not configure its shortcuts or launch it for you.

## Install and open

If you selected personal apps during bootstrap, open Rectangle from Applications.
To try it separately:

```sh
brew install --cask rectangle
open -a Rectangle
```

Use the free Rectangle app. The examples below do not require Rectangle Pro.

## First launch

1. Follow Rectangle’s prompt to open System Settings.
2. Go to **Privacy & Security > Accessibility** and enable Rectangle. This lets
   it move and resize app windows. macOS may ask you to authenticate.
3. Open Rectangle’s menu-bar icon and its settings. Find the shortcut list.
4. If you want it available after every login, enable its login/startup option.
   You can leave that off while trying it.

## A small starter shortcut set

Choose the actions below in Rectangle’s shortcut list and check or assign these
bindings. Existing settings and the preset selected on first launch can differ;
the shortcut list in your installed app is authoritative.

| Action | Suggested shortcut |
|---|---|
| Left Half | Control + Option + Left Arrow |
| Right Half | Control + Option + Right Arrow |
| Maximize | Control + Option + Return |
| Center | Control + Option + C |
| Restore | Control + Option + Backspace |
| Next Display | Control + Option + Command + Right Arrow |

In menus, `⌃` means Control, `⌥` Option, `⌘` Command, and `⇧` Shift.
Rectangle shortcuts act on the focused app window. WezTerm’s `Ctrl+a` leader
continues to control terminal panes and workspaces.

## Try a programming layout

1. Focus WezTerm and use **Left Half**.
2. Switch to your browser with Command + Tab and use **Right Half**.
3. Focus either window and use **Maximize** when you need more room.
4. Use **Restore** to return that window to its previous size and position.

Maximize keeps the window on the current desktop. macOS full-screen mode is a
separate action. You can also drag a window to a screen edge or corner, wait for
the placement preview, and release to snap it there.

## If something does not work

- Check that Rectangle is running and enabled in Accessibility settings.
- If a shortcut conflicts with an editor, change it in Rectangle’s settings or
  use its menu’s **Ignore app** option while that editor is focused.
- Some apps impose minimum window sizes, so a window may not fit an exact half.
- To stop using Rectangle, quit it from its menu and turn off its startup option.

## References

- [Official Rectangle usage guide](https://github.com/rxhanson/Rectangle#how-to-use-it)
- [Apple: allow accessibility apps to access your Mac](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac)
