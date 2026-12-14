# Domus Iagiellonica — Encyclopaedia 1936

Static React + Vite site describing the world of the *Domus Iagiellonica* Hearts of Iron IV mod on 1 January 1936: the register of 106 states, illustrated dossiers for the major powers, an interactive political map and a chronology from 1549 to 1936.

## Develop

```bash
npm ci
npm run dev      # local server
npm run build    # type-check and build into dist/
```

Routes are plain hashes (`#nations`, `#atlas`, `#chronology`, `#nation-<id>`), and `base: "./"` keeps every path relative, so `dist/` works from any static folder.

## Deploy

`.github/workflows/pages.yml` builds with Vite and publishes `dist/` to GitHub Pages on every push to `main`. In the repository settings, Pages must use **GitHub Actions** as its source.

## Content

| File | What it holds |
| --- | --- |
| `src/data/register.json` | The 106 states, generated from *Leaders 1936.docx* |
| `src/data/map-1936.json` | Map groups and regions, from the canonical *DOI 1936.json* |
| `src/data/dossiers/*.json` | National dossiers (sections, rosters, facts, anthems) |
| `src/data/timeline.json` | Chronology 1549–1936, following *DOI_timeline.docx* |
| `public/assets/` | Map, flags, portraits and anthems |

`tools/build_data.py` regenerated the register, map groups and dossiers from the previous site export and the canonical sources, applying the canon corrections of December 2026. Later edits can be made directly in the JSON files.
