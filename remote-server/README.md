# Files and clipboard between a server and a Mac

Small scripts for working on a Linux server from a Mac. The server never gets a
login on the Mac: it leaves files in a folder, and the Mac collects them.

| Script | Runs on | What it does |
|---|---|---|
| [`send-to-mac`](server/send-to-mac) | server | Queues files or folders for the Mac |
| [`fetch-from-server`](mac/fetch-from-server) | Mac | Collects them into `~/Downloads/from-server` every minute |
| [`pbcopy`](server/pbcopy) | server | Copies text to the clipboard of the device you're typing on |
| [`server-paste`](mac/server-paste) | Mac | Mac clipboard to the server's virtual screen |
| [`server-copy`](mac/server-copy) | Mac | The server's virtual screen to the Mac clipboard |

The last two are only for a browser running on the server's virtual screen, over
VNC for example. They need `xclip` on the server and use screen `:1`; set
`SERVER_DISPLAY` for another one.

## Set it up

You need SSH access to the server with a key, and `~/.local/bin` on your `PATH` on
both machines. Set `SERVER` to the name you use with `ssh`, then run the rest in
this folder on the Mac:

```bash
export SERVER=devbox

brew install rsync
ssh $SERVER 'mkdir -p ~/.local/bin'
scp server/* $SERVER:.local/bin/
mkdir -p ~/.local/bin
cp mac/fetch-from-server mac/server-copy mac/server-paste ~/.local/bin/

# Collect files every minute
sed "s/devbox/$SERVER/" mac/fetch-from-server.plist > ~/Library/LaunchAgents/local.fetch-from-server.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.fetch-from-server.plist
```

Keep the `export` line in your `~/.zshrc` if the name isn't `devbox`, because the
clipboard scripts read it too.

Then try it on the server:

```bash
echo hello > hello.txt && send-to-mac hello.txt
echo hello | pbcopy
```

The log is `~/Library/Logs/fetch-from-server.log`. To stop collecting files:
`launchctl bootout gui/$(id -u)/local.fetch-from-server`.

## Tell your agents

Agents only use this if they know about it. Add this to the instructions they
read on the server:

```text
To hand me a file or folder, run `send-to-mac PATH`. It arrives in
~/Downloads/from-server on my Mac within about a minute. Tell me the file name.
Never try to ssh or scp into the Mac, and never send secrets this way.
```
