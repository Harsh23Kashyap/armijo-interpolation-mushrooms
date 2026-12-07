# website

Static site for the study (Vite and TypeScript). Every number shown comes from claims.json through build/project_data.py.

- Install: `npm ci`
- Build: `npm run build` (writes dist/)
- Check: `npm run check` (projection back to claims)
- Preview: `npm run preview` (binds 127.0.0.1)
- Base path: set SITE_BASE before the build; default `./`.
- Export check: `python3 -B tools/check_export.py <exported sheet>`.
