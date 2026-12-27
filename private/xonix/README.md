# xonix (encrypted)

My notes for **xonix**, the always-on Linux server I use for remote development:
coding agents, terminals and a browser I can reach from my laptop or phone, so
work keeps running when the laptop is closed, offline or lost.

Everything that describes the server lives in one encrypted file,
`xonix.tar.gz.sops`. This README is the only readable part, so it says what the
bundle holds without saying anything about the server itself.

## What is inside

- `RUNBOOK.md`: what the server is, how to get in (and in when the usual way is
  broken), what runs there and why, how the browser, screen, clipboard and
  editor wiring work, monitoring and alerts, the traps found while setting it
  up, what to save before wiping it, a step-by-step rebuild, where every secret
  is kept, and what was still open.
- `server/`: copies of the server's own config files (shell, SSH, service units,
  window manager, helper scripts, system settings) at their real paths, a
  snapshot of its firewall rules, services and tool versions, the scripts that
  rebuild it, and one that lists work that exists only on the server.
- `mac/`: the small helper scripts on my laptop that talk to it, and
  `xonix-capture`, which refreshes the copies above from the live server.
- `pc/`: copies of the settings of my home PC. The runbook also says how the
  laptop, the server and the PC reach each other, and how to undo that.

No passwords, tokens or keys are in the bundle. Each secret is named by its
1Password item instead, and a file that holds a token is copied with the token
removed.

## Read it

It is encrypted with [sops](https://github.com/getsops/sops) for my age key (the
recipient in `.sops.yaml`), the same key as the rest of `private/`. On a
machine with that key at `~/.config/sops/age/keys.txt`:

```bash
private/xonix/xonix-bundle show            # print the runbook
private/xonix/xonix-bundle unpack ~/xonix  # unpack everything into ~/xonix
```

An agent can do the same: point it at this README.

## Update it

Refresh the copies from the server, edit the runbook, then encrypt it back and
commit the new `xonix.tar.gz.sops` through a pull request:

```bash
private/xonix/xonix-bundle unpack ~/xonix
~/xonix/mac/xonix-capture ~/xonix
private/xonix/xonix-bundle pack ~/xonix
```

`pack` refuses a folder that contains a likely secret (a 1Password service
account token, a Slack token or webhook, a private key, a GitHub token).
Delete the unpacked folder when done.

## How safe is this to publish

The bundle is age encryption (X25519 and ChaCha20-Poly1305) through sops. Without
the age key it cannot be read today. Ciphertext in a public repository stays
public forever, though, and a large future quantum computer could in principle
break X25519. That is why the bundle holds no secrets: if it were ever read, it
would show how the server is laid out, not how to get into it.
