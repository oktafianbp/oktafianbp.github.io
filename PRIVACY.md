# Privacy Notice

`https://oktafianbp.github.io/` operates as a zero-tracking, cookie-free static Progressive Web App.

## Telemetry & Analytics

- **Zero third-party ad/behavioral trackers** (no Google Analytics, Meta Pixel, or Hotjar).
- **Zero tracking cookies**.

## Client Storage Keys

Only essential functional preferences are stored strictly inside your local browser (`localStorage` / `sessionStorage`) and never transmitted to any server:

| Key | Storage | Purpose |
| :--- | :--- | :--- |
| `obp-theme-v9` | `localStorage` | Persists Daylight (`light`) or Dark (`dark`) theme choice. |
| `obp-lang` | `localStorage` | Persists English (`en`) or Bahasa Indonesia (`id`) UI language selection. |
| `obp-3d-mode` | `localStorage` | Persists 3D detail preference (`full` or `eco`). |
| `obp-hr-brief` | `sessionStorage` | Temporarily stores checked items in the Hiring Manager 5-line brief builder. |
| `obp-gh-live-v4` | `sessionStorage` | Caches optional manual GitHub API refresh responses for 10 minutes to respect API rate limits. |

## External Network Requests

- **Typography:** 100% self-hosted (`assets/fonts/*.woff2`, `font-src 'self'`); zero requests to Google Fonts.
- **`api.github.com`:** Triggered ONLY when clicking `Refresh API` explicitly; default load uses local build snapshot `data/repos_snapshot.json`.
- **`challenges.cloudflare.com`:** Loaded lazily ONLY if you expand the optional direct contact form inside the Contact dialog.
