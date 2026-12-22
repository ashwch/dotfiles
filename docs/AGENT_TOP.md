# Free memory without a restart

`agent-top` shows what coding agents are holding on to on a Linux server that
can't be restarted. It only reads; it never stops or deletes anything.

```bash
agent-top --watch
```

| Key | Action |
| --- | --- |
| `1` `2` `3` | Open Claude, Codex or Antigravity in a new Rex tab to clean up with you |
| `c` | Copy the same brief, to paste into any agent on the server |
| Arrows, `Space` | Scroll |
| `q` | Quit |

The agent checks each item, shows you a list, and waits for your yes. It asks to
trust the dotfiles folder the first time.

## What it shows

- **Agents:** `stale?` means quiet for 12 hours (`--stale 24` to change it), not
  finished. MEMORY is the agent and what it runs; TEMP is files its tab left in RAM.
- **Left running:** programs whose parent has ended, such as test servers.
- **Temp files:** `/tmp` is in RAM on Ubuntu 26.04, so forgotten files use memory
  until they are deleted. QUIET is the part nothing has touched for 12 hours.
- **File cache:** not a problem. Linux gives it back when programs need it.

It needs Linux with Rex running as a user service.
