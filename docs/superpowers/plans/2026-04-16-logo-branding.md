# Logo Branding Standardization — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace all `<Shield>` SVG branding with a shared `<Logo>` component that renders `logo.png` at the correct size in the nav, hero, and auth pages.

**Architecture:** Create `frontend/src/components/Logo.jsx` (one `<img>` element, `size` prop drives a CSS class). Add three CSS rules to `App.css`. Replace `<Shield>` in 4 callsites. No new dependencies.

**Tech Stack:** React 18, Vite, plain CSS (no Tailwind). `logo.png` served as a Vite public asset from `frontend/public/logo.png`.

---

### Task 1: Create Logo component and CSS rules

**Files:**
- Create: `frontend/src/components/Logo.jsx`
- Modify: `frontend/src/App.css` (add after `.nav-brand` block ~line 215; remove stale `.auth-logo svg` rule at line 1120 and floating `.hero-title .hero-icon` animation)

- [ ] **Step 1: Create `frontend/src/components/Logo.jsx`**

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

- [ ] **Step 2: Add CSS rules to `frontend/src/App.css`**

Find the `.nav-brand:hover` rule (around line 216) and insert immediately after it:

```css
/* ── Logo image ──────────────────────────────────────────────── */
.logo      { display: block; width: auto; flex-shrink: 0; }
.logo-nav  { height: 32px; }
.logo-hero { height: 64px; margin: 0 auto 0.4rem; }
.logo-auth { height: 48px; margin: 0 auto 1.5rem; }
```

- [ ] **Step 3: Remove stale `.auth-logo svg` rule**

In `App.css` around line 1120, delete this line (it styles the old SVG — now dead):

```css
.auth-logo svg { color: var(--accent); }
```

- [ ] **Step 4: Remove stale `.hero-title .hero-icon` block**

In `App.css` around lines 519–524, delete this block (the float animation on the old Shield SVG):

```css
.hero-title .hero-icon {
  color: var(--accent);
  filter: drop-shadow(0 0 18px var(--accent-glow-strong));
  flex-shrink: 0;
  animation: float 4s ease-in-out infinite;
}
```

Also remove the reference to `.hero-title .hero-icon` inside the `@media (prefers-reduced-motion: reduce)` block (around line 1457):

Find:
```css
  .hero-title .hero-icon,
```
Delete that one line.

- [ ] **Step 5: Verify no JS errors**

Run the dev server:
```bash
cd frontend && npm run dev
```
Expected: Vite starts with no errors. Open http://localhost:5173 — page loads (logo will still show Shield until Tasks 2–4).

---

### Task 2: Replace Shield in nav (App.jsx)

**Files:**
- Modify: `frontend/src/App.jsx` lines 3 and 116

- [ ] **Step 1: Update lucide-react import — remove `Shield`**

Line 3, change:
```jsx
import { Shield, Search, LayoutList, Sparkles, User, LogOut, LogIn, BookMarked, Sun, Moon, Monitor } from 'lucide-react'
```
to:
```jsx
import { Search, LayoutList, Sparkles, User, LogOut, LogIn, BookMarked, Sun, Moon, Monitor } from 'lucide-react'
```

- [ ] **Step 2: Add Logo import**

After line 3 (lucide import), add:
```jsx
import Logo from './components/Logo'
```

- [ ] **Step 3: Replace `<Shield>` in nav-brand**

Lines 115–118, change:
```jsx
<Link to="/" className="nav-brand">
  <Shield size={26} />
  <span>CodeGuardian</span>
</Link>
```
to:
```jsx
<Link to="/" className="nav-brand">
  <Logo size="nav" />
  <span>CodeGuardian</span>
</Link>
```

- [ ] **Step 4: Visual check**

With dev server running, open http://localhost:5173.
Expected: nav brand shows `logo.png` at 32px height, vertically centred beside "CodeGuardian" text. No stretching or layout shift.

---

### Task 3: Replace Shield in hero (HomePage.jsx)

**Files:**
- Modify: `frontend/src/pages/HomePage.jsx` lines 4 and 96

- [ ] **Step 1: Update lucide-react import — remove `Shield`**

Lines 3–7, change:
```jsx
import {
  Shield, Zap, Eye, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe, GitBranch, BarChart3,
  Cpu, ShieldCheck, Star, ArrowRight,
} from 'lucide-react'
```
to:
```jsx
import {
  Zap, Eye, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe, GitBranch, BarChart3,
  Cpu, ShieldCheck, Star, ArrowRight,
} from 'lucide-react'
```

- [ ] **Step 2: Add Logo import**

After the lucide import block, add:
```jsx
import Logo from '../components/Logo'
```

- [ ] **Step 3: Replace `<Shield>` in hero-title**

Line 96, change:
```jsx
<Shield size={52} className="hero-icon" />
```
to:
```jsx
<Logo size="hero" />
```

- [ ] **Step 4: Visual check**

Open http://localhost:5173.
Expected: hero shows `logo.png` at 64px height centred above "Code**Guardian**" headline. No float animation (removed in Task 1).

---

### Task 4: Replace Shield in LoginPage and RegisterPage

**Files:**
- Modify: `frontend/src/pages/LoginPage.jsx` lines 3 and 50
- Modify: `frontend/src/pages/RegisterPage.jsx` lines 3 and 51

- [ ] **Step 1: Update LoginPage lucide import — remove `Shield`**

Line 3, change:
```jsx
import { Shield, Github, Mail, Lock, AlertCircle, Loader } from 'lucide-react'
```
to:
```jsx
import { Github, Mail, Lock, AlertCircle, Loader } from 'lucide-react'
```

- [ ] **Step 2: Add Logo import to LoginPage**

After line 3, add:
```jsx
import Logo from '../components/Logo'
```

- [ ] **Step 3: Replace `<Shield>` in LoginPage**

Line 50, change:
```jsx
<Shield size={36} className="auth-logo" />
```
to:
```jsx
<Logo size="auth" />
```

- [ ] **Step 4: Update RegisterPage lucide import — remove `Shield`**

Line 3, change:
```jsx
import { Shield, Github, Mail, Lock, User, AlertCircle, Loader } from 'lucide-react'
```
to:
```jsx
import { Github, Mail, Lock, User, AlertCircle, Loader } from 'lucide-react'
```

- [ ] **Step 5: Add Logo import to RegisterPage**

After line 3, add:
```jsx
import Logo from '../components/Logo'
```

- [ ] **Step 6: Replace `<Shield>` in RegisterPage**

Line 51, change:
```jsx
<Shield size={36} className="auth-logo" />
```
to:
```jsx
<Logo size="auth" />
```

- [ ] **Step 7: Visual check — auth pages**

Navigate to http://localhost:5173/login and http://localhost:5173/register.
Expected: `logo.png` at 48px height, centred above the form card, with 1.5rem gap below it. No orange SVG accent colour (PNG renders its own colours).

---

### Task 5: Validation and commit

- [ ] **Step 1: Responsive validation**

Resize browser to these widths and confirm at each:

| Width | Check |
|-------|-------|
| 320px | Nav logo visible, not cropped; text "CodeGuardian" still readable |
| 768px | Hero logo proportional above headline |
| 1024px | Nav brand spacing correct between logo and nav links |
| 1440px | All three contexts sharp — no upscaling artefacts |

- [ ] **Step 2: Confirm no Shield SVG remains in branding spots**

```bash
grep -rn "hero-icon\|auth-logo svg" frontend/src/
```
Expected: no matches (or only `.auth-logo` base rule without `svg` child selector).

```bash
grep -n "Shield" frontend/src/App.jsx frontend/src/pages/HomePage.jsx frontend/src/pages/LoginPage.jsx frontend/src/pages/RegisterPage.jsx
```
Expected: only `ShieldCheck` in `HomePage.jsx` (used in SYNTHESIS_AGENTS data — correct, that's an agent icon not branding).

- [ ] **Step 3: Commit**

```bash
git add frontend/src/components/Logo.jsx \
        frontend/src/App.css \
        frontend/src/App.jsx \
        frontend/src/pages/HomePage.jsx \
        frontend/src/pages/LoginPage.jsx \
        frontend/src/pages/RegisterPage.jsx
git commit -m "feat(branding): replace Shield SVG with logo.png via shared Logo component"
```
