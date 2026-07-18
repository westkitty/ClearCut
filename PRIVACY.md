# Privacy Policy & Security Guarantee: ClearCut Local

## Privacy Commitments
- **Zero Cloud Processing:** All video decoding, AI matting, frame rendering, compositing, and video encoding occur 100% locally on your machine.
- **No Accounts or Logins:** The application requires no email, password, OAuth, or online account.
- **No Telemetry or Analytics:** No usage data, crash logs, or telemetry are transmitted.
- **Local Network Default:** By default, the server binds strictly to `127.0.0.1` (localhost).
- **Explicit Model Download:** Weights (RVM MobileNetV3 - 14.78 MB) are cached locally in `~/.cache/clearcut/`. No silent or unexpected background network calls occur.
- **Temporary Buffer Hygiene:** Extracted frame buffers and rendering caches are stored locally in the workspace directory and cleaned upon job completion or via `./clean.sh`.

## LAN Mode Security
When LAN mode is explicitly toggled by the user:
- The server displays a visible warning badge in the top bar.
- LAN mode can be disabled at any time with a single click.
