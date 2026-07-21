# Municipal HR Portal

Next.js 15 employee self-service portal. Talks only to the 8 whitelisted
methods in `municipal_hr.municipal_hr.api.portal` on the Frappe backend
(never `/api/resource` directly) — see `src/lib/api.ts`.

## Develop

```bash
npm install
cp .env.example .env.local   # point FRAPPE_URL at your bench site
npm run dev                  # http://localhost:3000
```

Requires the Frappe bench (`bench start`) running at `FRAPPE_URL` — requests
to `/frappe-api/*` are proxied there server-side (see `next.config.js`),
so the Frappe session cookie stays same-origin from the browser's view.

## Structure

- `src/app/[locale]/` — routes (en/mr), see `src/i18n/request.ts` for locales
- `src/lib/api.ts` — the only place that talks to the backend
- `src/components/` — Card, Button, Badge, ThemeToggle, LocaleToggle, TopBar
- `src/i18n/{en,mr}.json` — translation strings
- `src/styles/globals.css` — theme CSS variables (light/dark)
