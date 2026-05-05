# CodeGuardian Homepage Redesign — Design Spec
**Date:** 2026-04-14  
**Reference:** coderabbit.ai layout + aspect ratios  
**Animation level:** C (showstopper)  
**Approved by user:** yes

---

## 1. Goal

Redesign the CodeGuardian landing page (`HomePage.jsx` + `App.css` + `motionVariants.js`) to match CodeRabbit's visual quality: centered hero with spacious sections, large impact stats, continuous animations, and a language marquee. The existing pipeline structure is preserved — only presentation changes.

---

## 2. Section Order (new)

```
Hero (centered, full-viewport)
↓
Impact Stats Strip
↓
Specialist Agents (Phase 2)
↓
Pipeline Connector
↓
Synthesis Pipeline (Phase 3)
↓
How It Works
↓
Language Marquee
↓
CTA
```

---

## 3. Hero Section

### Layout
- Single centered column, `min-height: 100vh`, flex column, `align-items: center`, `text-align: center`
- No two-column split — CodeRabbit style
- `AnalysisPreview` card moves below the CTAs as a centered floating showcase

### Structure (top → bottom)
1. Animated badge — `<Sparkles> 7-Agent AI Pipeline`
2. Typewriter headline — `"Code smarter. Ship safer."` types out character by character, then the key words get gradient glow
3. Subtitle — `"AI-Powered Code Review & Security Analysis"`
4. Description — one sentence about the pipeline
5. Two CTA buttons — primary + ghost
6. `AnalysisPreview` card — centered, max-width 480px, floating animation

### Animations
| Element | Animation | Technique |
|---------|-----------|-----------|
| Badge | fade + slide up, then continuous glow pulse | framer-motion `STAGGER_ITEM` + CSS `glow-pulse` |
| Headline | typewriter — characters animate in 1 by 1 | framer-motion `animate` with `staggerChildren: 0.04` on each `<span>` character |
| Subtitle / description | fade + slide up with stagger | `STAGGER_ITEM` |
| CTAs | fade + slide up | `STAGGER_ITEM` |
| AnalysisPreview | `SLIDE_UP` enter, then continuous `float` keyframe | framer-motion enter + CSS animation |
| Hero background | 3 morphing gradient orbs, different speeds | CSS `orb-float-1/2` keyframes (existing) + new `orb-float-3` |
| Particle field | 20 small dots, each with randomised `y` loop | `motion.div` array with `animate={{ y: [0, -20, 0] }}` random duration/delay |

---

## 4. Impact Stats Strip

### Layout
Full-width strip, `background: var(--surface)`, `border-top/bottom: 1px solid var(--border-bright)`. Four stats in a horizontal flex row, separated by `1px` vertical dividers. Responsive: wraps to 2×2 on mobile.

### Stats
| Display | Label |
|---------|-------|
| `100%` | Automated Analysis |
| `< 60s` | Full Pipeline Run |
| `0` | Manual Review Steps |
| `A – F` | Instant Health Grade |

### Animations
- Strip: `SLIDE_UP` on `whileInView`
- Each number: animated counter using `useMotionValue` + `animate()` from framer-motion, fires once when strip enters viewport (`useInView` with `once: true`)
- `100` counts from 0→100 over 1.8s ease-out
- `60` (the seconds) counts 0→60
- `0` flips in with a scale+fade
- `A–F` types in character by character
- Stagger: 150ms between each stat

### Component
```jsx
function AnimatedStat({ value, label, isText }) { ... }
// value: number → uses useMotionValue counter
// isText: string → uses character stagger instead
```

---

## 5. Specialist Agents Section

### Changes from current
- Cards enter **from the left** (`x: -40 → 0`) with spring, staggered 120ms each
- Icon container: scale 1→1.15 spring on card hover (framer-motion `whileHover` on icon)
- Animated gradient border on hover: rotating `conic-gradient` via `@keyframes spin-gradient` on `::before`

### New CSS
```css
.feature-card::before {
  content: ''; position: absolute; inset: -1px; border-radius: inherit; z-index: -1;
  background: conic-gradient(from var(--angle), transparent 80%, var(--accent) 100%);
  opacity: 0; transition: opacity 0.3s;
}
@property --angle { syntax: '<angle>'; initial-value: 0deg; inherits: false; }
@keyframes spin-gradient { to { --angle: 360deg; } }
.feature-card:hover::before { opacity: 1; animation: spin-gradient 3s linear infinite; }
```

### New variant in motionVariants.js
```js
export const SLIDE_LEFT = {
  initial: { opacity: 0, x: -40 },
  animate: { opacity: 1, x: 0, transition: { type: 'spring', stiffness: 280, damping: 24 } },
}
```

---

## 6. Synthesis Pipeline Section

### Changes from current
- Cards enter **sequentially** with `STAGGER_SLOW` (80ms between children)
- Arrow circles: continuous `box-shadow` glow pulse via CSS keyframe
- Connecting line between each pair: `<div class="synth-line">` that animates `width: 0 → 100%` on viewport entry

### New variant
```js
export const STAGGER_SLOW = {
  initial: {},
  animate: { transition: { staggerChildren: 0.08, delayChildren: 0 } },
}
```

### Arrow glow pulse CSS
```css
@keyframes arrow-glow {
  0%,100% { box-shadow: 0 0 0 0 rgba(255,107,43,0.0); }
  50%      { box-shadow: 0 0 0 8px rgba(255,107,43,0.25); }
}
.synthesis-arrow { animation: arrow-glow 2s ease-in-out infinite; }
```

---

## 7. How It Works Section

### Changes from current
- Step number circles get an SVG **draw-in ring** on scroll entry: `stroke-dashoffset` animates 100→0
- Cards stagger from below with `STAGGER_ITEM`
- The `StepNumber` becomes a small component with a framer-motion SVG circle

---

## 8. Language Marquee (replaces chip grid)

### Layout
Two horizontal rows. Row 1 scrolls left. Row 2 scrolls right. Container has `overflow: hidden`. Each row contains the full chip list duplicated (`[chips][chips]`) so the scroll is seamless.

### CSS
```css
@keyframes marquee-left  { from { transform: translateX(0); }    to { transform: translateX(-50%); } }
@keyframes marquee-right { from { transform: translateX(-50%); } to { transform: translateX(0); } }
.marquee-track-left  { animation: marquee-left  28s linear infinite; }
.marquee-track-right { animation: marquee-right 28s linear infinite; }
.marquee-wrapper:hover .marquee-track-left,
.marquee-wrapper:hover .marquee-track-right { animation-play-state: paused; }
```

### Row split
- Row 1 (left): Python, JavaScript, TypeScript, React/JSX, Java, Go, Rust, C/C++
- Row 2 (right): C#, Ruby, PHP, Kotlin, Swift, Scala, Shell + repeats

---

## 9. CTA Section

### Changes from current
- Background card gets a **shimmer sweep**: a diagonal `rgba(255,255,255,0.04)` stripe that translates from left to right every 4s via `@keyframes shimmer-sweep`
- Entrance: `SLIDE_UP` on viewport

```css
@keyframes shimmer-sweep {
  0%   { transform: translateX(-100%) skewX(-20deg); }
  100% { transform: translateX(250%)  skewX(-20deg); }
}
.cta-section .card::after {
  content: ''; position: absolute; top: 0; left: 0; width: 40%; height: 100%;
  background: rgba(255,255,255,0.04);
  animation: shimmer-sweep 4s ease-in-out infinite;
}
```

---

## 10. Files Changing

| File | Changes |
|------|---------|
| `frontend/src/pages/HomePage.jsx` | Full rewrite of hero (centered), add `AnimatedStat`, add `AnimatedCounter`, add `Particles`, add marquee JSX, add draw-in step numbers |
| `frontend/src/App.css` | Hero centered styles, impact stats strip, marquee keyframes + styles, spin-gradient border, arrow glow, shimmer-sweep, particle styles |
| `frontend/src/lib/motionVariants.js` | Add `SLIDE_LEFT`, `STAGGER_SLOW` |

---

## 11. Constraints

- All animations via framer-motion or CSS keyframes — no new libraries
- `<MotionConfig reducedMotion="user">` at app root already handles reduced-motion users — all framer-motion animations collapse to instant; CSS keyframes need `@media (prefers-reduced-motion: reduce)` guards
- No Tailwind, no shadcn
- Token-driven colors only — no raw hex in JSX
- Mobile: marquee stays (works on mobile), particles hidden on `max-width: 640px`, typewriter still runs
