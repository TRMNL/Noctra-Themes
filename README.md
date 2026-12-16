# Noctra themes

Color themes for [Noctra](https://github.com/TRMNL/NoctraReader). In the app:
**More → Appearance → Theme**. Themes listed here show up under **Get themes**.

| Theme | Look |
|-------|------|
| Ember | Ink black with a vermilion accent; warm paper in light mode |
| Sakura | Blossom pink on cream; plum at night |
| Abyss | Deep-sea navy with a cyan glow (dark only) |
| Paper | Pure black-and-white monochrome |

## Make a theme in 5 minutes

1. Copy [`template.json`](template.json) to `themes/<your-id>.json`.
2. Change `id` (must match the file name), `name`, `author` and the colors.
3. **Try it on your phone:** copy the file to your phone, then in Noctra open
   **Theme → ⋮ → Import from file**. Fix anything the app reports and re-import.
4. Open a pull request. A check validates your file; once merged it is
   published to everyone within a minute or two.

To check locally: `python tools/build_index.py --check`.

## The format

```json
{
  "id": "my-theme",
  "name": "My Theme",
  "author": "Your name",
  "version": "1.0.0",
  "description": "One sentence about the look.",
  "corner_radius": 12,
  "dark":  { "primary": "#F4572D", "background": "#111113" },
  "light": { "primary": "#D4431B", "background": "#F5F0E8" }
}
```

| Field | Required | Notes |
|-------|----------|-------|
| `id` | yes | 1-40 lowercase letters, digits or dashes. Same as the file name. |
| `name` | yes | Up to 40 characters. |
| `version` | yes | `MAJOR.MINOR.PATCH`. Raise it when you change the theme so people get the update. |
| `author`, `description` | no | Shown in the theme store. |
| `corner_radius` | no | Roundness of cards and covers in dp, 0-32. Default 14. |
| `layout` | no | Which version of each screen the theme uses, see below. Leave it out for the standard look. |
| `dark`, `light` | at least one | A palette. A theme with only one is always shown that way. |

### Layout

A theme can change how screens are laid out, not just their colors:

```json
"layout": { "library": "spotlight", "details": "banner" }
```

| Key | `classic` (default) | Other choice |
|---|---|---|
| `library` | Plain grid of your series. | `spotlight`: a big "Continue reading" card with the cover art above the grid. |
| `details` | Small cover beside the title. | `banner`: full-width cover art behind the title. |

Ember uses both; every other theme here keeps the standard layout.

### Colors

Each palette needs `primary` (the accent: buttons, badges, progress) and
`background`. Everything else is optional: the app works out sensible values
from those two, so start small and add roles only where you want control.
Colors are `#RRGGBB` or `#AARRGGBB`.

| Role | Used for |
|------|----------|
| `primary`, `on_primary` | Accent color and the text/icons on it |
| `primary_container`, `on_primary_container` | Softer accent areas (selected items) |
| `secondary`, `on_secondary`, `secondary_container`, `on_secondary_container` | Chips, tabs, secondary buttons |
| `tertiary`, `on_tertiary` | Small highlights (e.g. the "Ongoing" dot) |
| `background`, `on_background` | Screen background and its text |
| `surface`, `on_surface`, `surface_variant`, `on_surface_variant` | Bars, sheets; muted text uses `on_surface_variant` |
| `surface_container_lowest` … `surface_container_highest` | Cards and raised areas, from flattest to most raised |
| `outline`, `outline_variant` | Borders and dividers |
| `error`, `on_error` | Error messages |

Tip: keep enough contrast between text and its background (aim for 4.5:1).

## How the repository works

`tools/build_index.py` checks every file in `themes/` and builds `dist/`
(the files plus an `index.json` with checksums). On every push to `main` the
workflow publishes `dist/` to the `repo` branch, which the app reads from
`https://raw.githubusercontent.com/TRMNL/Noctra-Themes/repo/index.json`.
Anyone can host their own theme repository the same way and add it in the app
under **Theme → ⋮ → Repositories**.
