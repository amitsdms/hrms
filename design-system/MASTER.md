# Municipal HRMS — Design System Master

**Project:** Municipal HR Management System on Frappe  
**Target:** Frappe Admin (Desk) + Next.js Employee Portal  
**Bilingual:** English + Marathi (देवनागरी)  
**Date:** 2026-07-20  

---

## I. Visual Identity

### Style Pattern
**Professional Governance + Clean Minimalism**

- Flat design with subtle elevation (shadows for depth, no skeuomorphism)
- Clear hierarchy via typography size, weight, color
- High contrast, accessible color pairs (4.5:1 minimum WCAG AA)
- Consistent 8px/8dp spacing rhythm
- SVG icons (Heroicons, Lucide style, 24px base)

### Color Palette (Light/Dark Mode)

#### Semantic Tokens

**Light Mode:**
- `background`: #FFFFFF
- `surface`: #F9FAFB (cards, elevated containers)
- `on-surface`: #1F2937 (primary text)
- `on-surface-secondary`: #6B7280 (secondary text)
- `divider`: #E5E7EB
- `primary`: #2563EB (action, CTA, active state)
- `primary-hover`: #1D4ED8
- `error`: #EF4444 (validation, danger)
- `success`: #10B981 (confirmation, approved)
- `warning`: #F59E0B (alert)
- `info`: #3B82F6 (neutral, help)

**Dark Mode:**
- `background`: #111827
- `surface`: #1F2937 (cards)
- `on-surface`: #F3F4F6 (primary text)
- `on-surface-secondary`: #9CA3AF (secondary text)
- `divider`: #374151
- `primary`: #3B82F6 (lighter blue for dark mode)
- `primary-hover`: #2563EB
- `error`: #F87171
- `success`: #34D399
- `warning`: #FBBF24
- `info`: #60A5FA

### Typography

**Font Stack:**
- **Body:** -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif
- **Monospace:** "Monaco", "Courier New", monospace
- **Marathi:** Noto Sans Devanagari (system default, wkhtmltopdf)

**Scale (rem):**
| Role | Size | Weight | Line Height |
|------|------|--------|-------------|
| Display | 2.25rem | 700 | 1.2 |
| Heading 1 | 1.875rem | 700 | 1.2 |
| Heading 2 | 1.5rem | 600 | 1.3 |
| Heading 3 | 1.25rem | 600 | 1.3 |
| Body Large | 1rem | 400 | 1.5 |
| Body | 0.9375rem | 400 | 1.5 |
| Body Small | 0.875rem | 400 | 1.5 |
| Label | 0.75rem | 500 | 1.5 |

---

## II. Frappe Admin (Desk) — Municipal Branding

### Principles
- Decluttered: Hide ERPNext/Frappe modules irrelevant to HR (Selling, Buying, Stock, etc.)
- Governance-first: Emphasize audit, approvals, compliance
- Bilingual: All labels in English + Marathi

### Workspace Structure

**Municipal HR** (single primary workspace):
- **Quick Links:** Employees, Attendance, Leave Applications, Payroll Entry, Sanctioned Posts
- **Reports:** Employee Register, Vacancy Position, Attendance Summary, Leave Balance
- **Settings:** Municipal HR Settings, Roles & Permissions, Device Configuration
- **Audit:** Version Log (read-only for HRMS Auditor role)

### Branding Assets
- **Logo:** Municipal crest/seal (slot in workspace header)
- **Colors:** Use primary (#2563EB) for accent buttons; governance gray (#374151 dark / #E5E7EB light) for secondary
- **Corporation Name:** Configurable in Municipal HR Settings (EN + MR)

### Navigation
- **Top Bar:** Frappe logo replaced with corporation name + logo
- **Sidebar:** Single "Municipal HR" sidebar section; no ERPNext/Buying/Selling visible to HR roles
- **Breadcrumb:** Consistent at top of page

### Key Pages (DocType Forms)

All follow Frappe standard form UX but with custom CSS:

- **Employee:** Sanctioned Post + Marathi Name fields prominent
- **Service Book Entry:** Append-only badge, no cancel/amend buttons
- **Leave Application:** Workflow states clear, balance chips visible
- **Payroll Entry:** Freeze date warning if not locked
- **Sanctioned Post:** Filled/Vacant counts live-updated

---

## III. Next.js Employee Portal — Bilingual, Clean, Accessible

### Principles
- **Employee-first:** Simple, fast, uncluttered
- **Bilingual:** English ↔ Marathi toggle via locale switcher
- **Dual theme:** Light (default) ↔ Dark, persistent in localStorage
- **Accessible:** WCAG AA (4.5:1 contrast), keyboard nav, screen reader friendly
- **Mobile-first:** Responsive 375px → 768px → 1280px

### Screens

#### 1. Login
- Frappe session auth (cookie-based)
- Locale + theme selector (preserved across sessions)
- Optional Higgsfield illustration slot (top-right corner, non-intrusive)
- "Forgot password?" → Frappe reset flow

#### 2. Dashboard
- **Cards (4-column grid, responsive):**
  - Greeting (personalized: "नमस्कार, [Name]!")
  - Leave balance chips (CL, EL, HPL with %)
  - Pending approvals count
  - Last payslip date + net pay (masked option)
- **Quick actions:** Apply Leave, View Payslip, Edit Profile
- **Skeleton loaders:** Until data loads

#### 3. Leave → Apply
- **Balance breakdown:** Type, credit, available, carry-forward
- **Date pickers:** Mobile-friendly (native input type="date")
- **Overlap check:** Real-time from API
- **Confirmation:** Toast after submit + redirect to history
- **Cancel:** "Cancel leave" with reason prompt if applied/recommended

#### 4. Leave → History
- **Filterable list:** Status (Applied, Approved, Rejected, Cancelled), Type
- **Cards:** Date range, type, reason, current status, can cancel (if pre-start)
- **Pagination:** 10 per page (lazy-load next)

#### 5. Payslips
- **List:** Month, net pay, view/download
- **Detail modal:** Full breakdown (bilingual labels), print button
- **PDF:** Bilingual format (corp header, Devanagari numerals in MR context)

#### 6. Profile
- **Read-only:** Employee ID, Name (EN + MR), DOB, Department, Designation
- **Editable:** Phone, Email
- **View:** Address, Qualifications (expandable)

#### 7. Theme + Locale Switcher
- **Top-right corner:** Toggle icons (☀️/🌙 theme, 🌐 locale EN/मराठी)
- **Persistent:** localStorage `theme` / `locale`
- **Instant:** No page reload

### Typography & Spacing

**Spacing scale (Tailwind compatible):**
- 4px (xs), 8px (sm), 12px (md), 16px (lg), 24px (xl), 32px (2xl)

**Text sizes (mobile → desktop):**
- Body: 16px (mobile) → 16px (desktop)
- Small: 14px → 14px
- Label: 12px → 12px

**Line height:** 1.5 (body), 1.3 (headings)

### Components

**Buttons:**
- Primary: solid background (#2563EB), white text, hover/active state clear
- Secondary: outline, hover fills background
- Danger: red background, white text
- Disabled: 50% opacity, cursor-not-allowed
- Touch: min 44×44px hit area

**Cards:**
- White background (light) / #1F2937 (dark)
- Subtle shadow (4px offset, 12% blur, 8% opacity)
- Padding: 16px
- Radius: 8px
- Divider between sections if complex

**Modal/Sheet:**
- Overlay: 40% black scrim (light) / 60% (dark for readability)
- Slide-up animation (150ms ease-out)
- Close button (X) top-right + swipe-down to dismiss
- Escapes on ESC key

**Forms:**
- Label + Input + Helper text (vertical stack)
- Error message below input (red text, icon)
- Validation on blur (not keystroke)
- Select/DatePicker: native mobile, styled wrapper web

**Badges/Chips:**
- Applied: Blue badge
- Approved: Green badge
- Rejected: Red badge
- Cancelled: Gray badge
- Leave balance: Teal chip with percentage

### Accessibility (WCAG AA)

- Contrast: 4.5:1 normal text, 3:1 large (18px+)
- Focus ring: 2px blue outline, visible keyboard nav
- Alt text: All images descriptive
- Aria-labels: Icon buttons
- Form labels: Associated via `<label htmlFor>`
- Error messages: aria-live="polite" announcement
- Keyboard: Tab through all focusable elements, Enter/Space to activate
- Screen reader: Meaningful heading hierarchy (h1 page title, h2 sections)

### Dark Mode Strategy

**CSS Variable Pattern:**
```css
:root {
  --bg: #FFFFFF;
  --surface: #F9FAFB;
  --text: #1F2937;
  --text-secondary: #6B7280;
}

[data-theme="dark"] {
  --bg: #111827;
  --surface: #1F2937;
  --text: #F3F4F6;
  --text-secondary: #9CA3AF;
}
```

**Implementation:** Tailwind `dark:` prefix OR custom CSS vars + class toggle.

### Bilingual (i18n)

**Locale:** `en` (default), `mr` (Marathi)  
**Format:** Next.js `next-intl` middleware + JSON files.

**Key strings:**
- EN: "Leave Balance" → MR: "रजा शिल्लक"
- EN: "Approved" → MR: "मंजूर"
- EN: "Apply Leave" → MR: "रजा अर्ज"

**Numbers in Marathi:** Devanagari numerals (०–९) via Intl.NumberFormat with `mr-IN` locale.

---

## IV. Shared Rules (Both Surfaces)

### Animation
- Micro-interactions: 150ms (buttons, toggles)
- Page transitions: 200ms
- Loading spinners: Smooth, continuous rotation
- No animation if `prefers-reduced-motion: reduce`

### Icons
- Use: Heroicons or Lucide (24px, consistent stroke)
- No emojis for UI controls
- Color: Inherit from text color or semantic token

### Links & CTA
- Underlined or colored distinctly from body text
- Hover: Color shift or underline appears
- No color-only indication; include text

### Loading States
- Skeleton screens for data > 300ms delay
- Spinner + "Loading..." text for operations
- Never show empty state mid-load

### Error Handling
- User-facing messages: Clear, actionable, not technical
- API errors: Bilingual message from `municipal_hr/api/` methods
- Retry button for transient failures

---

## V. Build Checklist Before Ship

### Accessibility
- [ ] Contrast 4.5:1 body text, 3:1 large text (use WebAIM contrast checker)
- [ ] Focus ring visible on all interactive elements
- [ ] Keyboard-navigable (Tab, Enter, ESC)
- [ ] Screen reader test (NVDA/VoiceOver): headings, form labels, buttons labeled
- [ ] Alt text on all meaningful images

### Performance
- [ ] Images WebP/AVIF with responsive srcset
- [ ] Lazy load below-fold components (Next.js Image, dynamic import)
- [ ] Fonts preloaded (critical only, use `font-display: swap`)
- [ ] No CLS (Cumulative Layout Shift): reserve space for images/async content
- [ ] Touch target min 44×44px

### Light/Dark Mode
- [ ] Both themes tested on actual device/browser
- [ ] Contrast verified separately per theme
- [ ] No hardcoded colors; use semantic tokens
- [ ] Borders/dividers visible in both modes

### Responsive
- [ ] 375px (small phone): no horizontal scroll, readable text
- [ ] 768px (tablet): adaptive spacing
- [ ] 1280px+ (desktop): optimal line length
- [ ] Landscape orientation: layout adapts

### Bilingual
- [ ] All user-facing strings wrapped in translation function
- [ ] Marathi numerals in MR context (via Intl.NumberFormat)
- [ ] Locale switcher works, persists
- [ ] Form labels translated, not just content

---

## VI. File Structure (Portal)

```
apps-portal/
├── src/
│   ├── app/
│   │   ├── [locale]/
│   │   │   ├── layout.tsx (root)
│   │   │   ├── page.tsx (dashboard)
│   │   │   ├── login/
│   │   │   ├── leave/
│   │   │   │   ├── apply/
│   │   │   │   ├── history/
│   │   │   ├── payslips/
│   │   │   └── profile/
│   │   └── api/
│   ├── components/
│   │   ├── Card.tsx
│   │   ├── Button.tsx
│   │   ├── ThemeToggle.tsx
│   │   ├── LocaleToggle.tsx
│   │   └── ...
│   ├── lib/
│   │   ├── api.ts (Frappe REST client)
│   │   ├── auth.ts
│   │   └── utils.ts
│   ├── i18n/
│   │   ├── en.json
│   │   └── mr.json
│   └── styles/
│       ├── globals.css (theme vars, reset)
│       └── ...
├── public/
├── next.config.js (next-intl, image optimization)
└── tailwind.config.js (theme tokens)
```

---

## VII. Handoff to Implementation

**For Frappe Admin:**
1. Use FSD §4.1–§4.9 task list as checklist
2. Implement fixtures (roles, custom fields) per task
3. Apply desk CSS theme from `municipal_hr/public/css/desk_theme.css`
4. Test on actual Frappe instance

**For Next.js Portal:**
1. Follow 8 whitelisted API methods (§4.8 FSD)
2. Match component colors/spacing to this MASTER
3. Use page-specific overrides in `design-system/pages/` if needed
4. Test light/dark + EN/MR before deploy

---

*Design System v1.0 — 2026-07-20*
