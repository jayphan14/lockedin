# Lockedin
Tiny script to block or unblock LinkedIn and Instagram across all browsers on macOS by editing `/etc/hosts`.

## How it works: 
Redirect all variations of those domains to a random fake IP (localhost in this case)

## Commands

- `disable` - disable LinkedIn and Instagram right now
- `enable` - enable LinkedIn and Instagram right now

## Usage

From this folder:

```bash
cd /Users/jayphan/src/no-linkedin
```

Disable LinkedIn and Instagram now:

```bash
sudo python3 main.py disable
```

Enable LinkedIn and Instagram again:

```bash
sudo python3 main.py enable
```

Optional preview without editing hosts:

```bash
python3 main.py disable --dry-run
python3 main.py enable --dry-run
```

## Notes

- `sudo` is required because `/etc/hosts` is protected.
- The script creates a backup before each real change:
  - `/etc/hosts.bak.YYYYMMDD-HHMMSS`
- If LinkedIn or Instagram still loads briefly after a change, close/reopen the browser or wait for DNS cache refresh.
