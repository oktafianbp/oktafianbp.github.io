# Privacy Notice

`https://oktafianbp.github.io/` operates as a zero-tracking, cookie-free static Progressive Web App.

## Telemetry & Analytics

- **Zero third-party analytics scripts** (no Google Analytics, Meta Pixel, Hotjar, or ad beacons).
- **Zero tracking cookies**.

## Client Storage Keys

Only essential functional preferences are stored strictly inside your local browser (`localStorage` / `sessionStorage`) and never transmitted to any server:

| Key | Storage | Purpose |
| :--- | :--- | :--- |
| `obp-theme` | `localStorage` | Persists Daylight (`light`) or Control Room Dark (`dark`) theme choice. |
| `obp-dock` | `localStorage` | Persists desktop navigation rail expanded/collapsed preference. |
| `obp-lang` | `localStorage` | Persists English (`en`) or Bahasa Indonesia (`id`) UI language selection. |
| `obp-gh-live-v4` | `sessionStorage` | Caches optional manual GitHub API refresh responses for 10 minutes to respect API rate limits. |

## External Network Requests

- `fonts.googleapis.com` / `fonts.gstatic.com`: Typography stylesheets (`Plus Jakarta Sans`, `Source Serif 4`, `IBM Plex Mono`).
- `api.github.com`: Triggered ONLY when clicking `Refresh Live GitHub API` explicitly; default load uses local build snapshot `data/repos_snapshot.json`.
