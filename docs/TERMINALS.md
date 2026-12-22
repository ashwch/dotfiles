# Terminal shortcuts

Rex and tmux share the `Ctrl-a` prefix, so the main keys are the same in both.
Ghostty and cmux read one config and use the Mac's `Cmd` keys.

## Rex and tmux

| Action | Rex | tmux |
| --- | --- | --- |
| Split right | `Ctrl-a \|` | `Ctrl-a \|` |
| Split down | `Ctrl-a -` | `Ctrl-a -` |
| Move between panes | `Ctrl-a h/j/k/l` or `Alt+Arrow` | `Ctrl-a h/j/k/l` |
| Resize panes | `Ctrl-a H/J/K/L` or `Shift+Arrow` | `Ctrl-a H/J/K/L` |
| Zoom a pane | `Ctrl-a z` | `Ctrl-a z` |
| Close a pane | `Ctrl-a x` | `Ctrl-a x` |

Rex only:

| Shortcut | Action |
| --- | --- |
| `Ctrl-a c` | New tab |
| `Alt+1` to `Alt+9` | Go to a tab |
| `Ctrl-a X` | Close the tab |
| `Ctrl-a S` / `N` / `R` | Switch, create or rename a session |
| `Ctrl-a =` | Make panes equal |
| `Ctrl-a r` | Reload the config |

Rex also restarts Claude Code, Codex, Antigravity and Pi after a reboot with the
options they were started with.

tmux only:

| Shortcut | Action |
| --- | --- |
| `Ctrl-a d` | Detach |
| `Ctrl-a Tab` | Copy any visible text (extrakto) |
| `Ctrl-a Space` | Copy with hints (thumbs) |
| `Ctrl-a u` | Open a URL (fzf-url) |

`tmux-session` lists the running sessions and starts new ones. `Ctrl-f` in the
list picks a folder.

## Ghostty and cmux

| Shortcut | Action |
| --- | --- |
| `Cmd+D` | Split right |
| `Cmd+Shift+D` | Split down |
| `Cmd+Option+Arrow` | Move between panes |
| `Cmd+Ctrl+Arrow` | Resize panes |
| `Cmd+Shift+Enter` | Zoom a pane |
| `Cmd+W` | Close a pane |
| `Cmd+T` | New tab |
| `Cmd+N` | New window or workspace |
