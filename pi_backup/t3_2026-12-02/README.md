# T3 traffic-light Pi: settings snapshot 2026-12-02 10:26 (secrets removed)

Read-only backup of the running T3 Pi (hostname `trafficlight`, 192.168.50.99), made with
`04_Ecar_link\code\PI_Trafficlight\backup_check.sh` (outside this repo). Nothing on the Pi was changed.

| Folder | What |
|---|---|
| `files/etc/trafficlight/` | `settings.json` (`_version` 34), `versions/` v0001-v0034, `layout.json`, `drawing.json`, `flow.json`, `setup.json` |
| `files/etc/systemd/system/` | `trafficlight.service`, `trafficlight-web.service` |
| `files/etc/mosquitto/` | `mosquitto.conf`, `conf.d/trafficlight.conf` |
| `files/etc/NetworkManager/system-connections/` | Wi-Fi and eth0 profiles, **keys removed** |
| `files/etc/sudoers.d/`, `files/etc/hosts`, `files/etc/hostname`, `files/boot/` | system files |
| `info/` | system, network, services, software (pip freeze), `opt_sha256.txt` = sha256 of every file in `/opt/trafficlight` |

Removed on purpose (only in the full local backup): Wi-Fi keys (`psk=`), password fields in the JSON files
(replaced by `<REMOVED>`), `users.json` (web user hashes), `audit.log`, the controller log, the `/opt/trafficlight` tarball.

Program code is not copied here: it is this repo. On 2026-12-02 every `t3/*.py` and `web/*.py` on the Pi had the same
hash as on 2026-11-04 (`T3_PI_CURRENT_VERSION.md`); `app.py` = commit 1933cb5, `web/server.py` = 4013f08 (one unused
import line older than the repo, no effect).

Full backup (with secrets, keep private): `C:\TPCAP_TRAFFIC_LIGHT\99_archive\tl_pi_backup\tl_backup_20261202_1026.tar.gz`
(sha256 c100d380dff4d1fbc062ba153e788ec9bd3f6691ec8cc4228e6f1c5713b08ca4). Check notes: `CHECK_20261202.md` next to it.
