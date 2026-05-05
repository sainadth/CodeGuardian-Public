# Logo Branding Standardization — Design Spec

**Date:** 2026-04-16
**Status:** Approved

---

## Problem Summary

`logo.png` (1564×1668 RGBA, portrait ~0.937 ratio) exists in `frontend/public/` but is unused. All branding spots currently render a `<Shield>` SVG from lucide-react. This creates visual inconsistency — the real brand logo is never shown.

Three spots need updating:
- Nav brand (App.jsx) — `<Shield size={26} />`
- Hero title (HomePage.jsx) — `<Shield size={52} className="hero-icon" />`
- Login + Register pages — `<Shield size={36} className="auth-logo" />`

---

## Affected Files

| File | Change |
|------|--------|
| `frontend/src/components/Logo.jsx` | **Create** — shared Logo component |
| `frontend/src/App.css` | **Modify** — add `.logo`, `.logo-nav`, `.logo-hero`, `.logo-auth` rules; remove orphaned `.auth-logo svg` rules |
| `frontend/src/App.jsx` | **Modify** — replace `<Shield size={26} />` with `<Logo size="nav" />`; remove unused `Shield` import |
| `frontend/src/pages/HomePage.jsx` | **Modify** — replace `<Shield size={52} className="hero-icon" />` with `<Logo size="hero" />`; remove unused `Shield` import |
| `frontend/src/pages/LoginPage.jsx` | **Modify** — replace `<Shield size={36} className="auth-logo" />` with `<Logo size="auth" />`; remove unused `Shield` import |
| `frontend/src/pages/RegisterPage.jsx` | **Modify** — replace `<Shield size={36} className="auth-logo" />` with `<Logo size="auth" />`; remove unused `Shield` import |

---

## Architecture

### Logo Component

**File:** `frontend/src/components/Logo.jsx`

```jsx
export default function Logo({ size = 'nav' }) {
  return (
    <img
      src="/logo.png"
      alt="CodeGuardian"
      className={`logo logo-${size}`}
      draggable={false}
    />
  )
}
```

- `size` prop: `'nav'` | `'hero'` | `'auth'`
- `draggable={false}` prevents accidental drag interactions
- No width attribute — width is always `auto`, driven by CSS height constraint

### CSS Rules (added to App.css)

```css
.logo          { display: block; width: auto; flex-shrink: 0; }
.logo-nav      { height: 32px; }
.logo-hero     { height: 64px; }
.logo-auth     { height: 48px; margin: 0 auto 1.5rem; }
```

**Why height-driven:** The logo is portrait (taller than wide). Setting `height` + `width: auto` locks the aspect ratio at every viewport. Setting `width` instead would cause vertical distortion as containers resize.

**`flex-shrink: 0`:** Prevents the nav logo from squashing when nav items crowd the brand area on narrow screens.

---

## Sizing Rationale

| Context | Height | Rendered width (approx) | Rationale |
|---------|--------|--------------------------|-----------|
| Nav | 32px | ~30px | Fits 60px navbar with 14px breathing room |
| Hero | 64px | ~60px | Prominent but not overshadowing headline |
| Auth | 48px | ~45px | Balanced above login/register form card |

### Responsive behaviour

No breakpoint overrides needed. `width: auto` means the logo scales proportionally at all widths. The nav logo is `flex-shrink: 0` so it never compresses below 32px.

---

## Validation Checklist

- [ ] 320px — nav logo visible, not cropped or overflowing
- [ ] 768px — hero logo aligned above headline, correct proportion
- [ ] 1024px — nav brand spacing looks correct alongside nav links
- [ ] 1440px — hero and nav both render sharply (PNG is 1564px wide — no upscaling artefacts)
- [ ] No width/height stretching in any context
- [ ] Dark background maintained — logo uses RGBA so transparent areas show through correctly
- [ ] No layout shift on load (dimensions fixed in CSS, not content-dependent)

---

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| PNG loads later than SVG, causing layout shift | Fixed CSS `height` reserves space before image loads |
| Logo looks blurry on Retina/HiDPI | Source is 1564px — at 32px render it's ~49× oversampled. No blur possible. |
| Orphaned `.auth-logo svg` CSS rule | Remove it in the same CSS edit to avoid dead rules |
| `Shield` left in imports after removal | Remove from each file's lucide-react import line |

---

## Out of Scope

- Favicon/metadata (already using PNG favicons from `frontend/public/`)
- `logo.xcf` (source file, not deployed)
- Any other pages not listed above
