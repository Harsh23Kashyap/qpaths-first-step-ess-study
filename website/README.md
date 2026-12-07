# website

Static site built with Vite and TypeScript. Every number it shows comes from `claims.json` or `claims-allow.txt`.

- `build/project_data.py` writes `public/data.json` from validated results only; `build/check_projection.py` compares every field of `dist/data.json` back to `claims.json` and `results/`.
- `tools/check_export.py` checks a comparison exported from the bench against `data.json`.
- `UI-SPEC.md` is the design spec, `UNSLOP_REVIEW.md` the screenshot review, `palette.json` the checked colour pairs.

```
npm ci
npm run build
npm run check
npm run preview
```

`npm run build` runs `build/project_data.py` and then `vite build` into `dist/`. `SITE_BASE` sets the base path (default `./`). Preview binds 127.0.0.1.
