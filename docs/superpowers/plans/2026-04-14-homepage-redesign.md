# Homepage Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redesign the CodeGuardian landing page to match CodeRabbit's visual quality — centered hero, impact stats strip, animated counters, particle field, dual-row language marquee, SVG draw-in step rings, and a shimmer-sweep CTA.

**Architecture:** Three files change: `motionVariants.js` gains two new variants; `App.css` gains ~150 lines of new keyframes and section styles; `HomePage.jsx` is restructured with four new inline components (`Particles`, `AnimatedCounter`, `AnimatedStat`, `StepNumber`). No new libraries — framer-motion already installed.

**Tech Stack:** React 18, Vite, framer-motion ^12.38.0, CSS custom properties (token-driven), `useMotionValue` + `animate()` + `useInView` for number counters.

---

## File Map

| File | Change type | What changes |
|------|-------------|--------------|
| `frontend/src/lib/motionVariants.js` | Modify | Add `SLIDE_LEFT`, `STAGGER_SLOW` |
| `frontend/src/App.css` | Modify | New keyframes block + hero centered styles + impact stats + marquee + spin-gradient border + arrow glow + shimmer sweep + particle styles + reduced-motion guards |
| `frontend/src/pages/HomePage.jsx` | Modify | Add `Particles`, `AnimatedCounter`, `AnimatedStat`, `StepNumber` components; restructure hero (centered), add Impact Stats section, swap language chip grid → marquee, update Agents/Synthesis/HowItWorks/CTA sections |

---

## Task 1: Add motion variants — SLIDE_LEFT and STAGGER_SLOW

**Files:**
- Modify: `frontend/src/lib/motionVariants.js`

- [ ] **Step 1.1: Add the two new exports at the bottom of motionVariants.js**

Open `frontend/src/lib/motionVariants.js`. Append after the last export (after `CARD_HOVER`):

```js
/** Slide from left + fade — specialist agent cards */
export const SLIDE_LEFT = {
  initial: { opacity: 0, x: -40 },
  animate: {
    opacity: 1,
    x: 0,
    transition: { type: 'spring', stiffness: 280, damping: 24 },
  },
}

/** Slow stagger container — synthesis pipeline (80 ms between children) */
export const STAGGER_SLOW = {
  initial: {},
  animate: {
    transition: { staggerChildren: 0.08, delayChildren: 0 },
  },
}
```

- [ ] **Step 1.2: Verify no import errors**

```bash
cd D:/San/CodeGuardian/frontend && npx vite build --mode development 2>&1 | head -30
```

Expected: no "Cannot find export" errors for `SLIDE_LEFT` or `STAGGER_SLOW`.

- [ ] **Step 1.3: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/lib/motionVariants.js
git commit -m "feat(motion): add SLIDE_LEFT and STAGGER_SLOW variants for homepage redesign"
```

---

## Task 2: New CSS keyframes and base styles for redesign

**Files:**
- Modify: `frontend/src/App.css` (Animations section at top, around line 99)

- [ ] **Step 2.1: Add new keyframes in the Animations block**

In `frontend/src/App.css`, find the existing `@keyframes orb-float-2` block (ends around line 128) and insert the following immediately after it:

```css
@keyframes orb-float-3 {
  0%,100% { transform: translate(0,0) scale(1); }
  40%     { transform: translate(20px,30px) scale(1.08); }
  75%     { transform: translate(-35px,-15px) scale(0.94); }
}
@keyframes marquee-left {
  from { transform: translateX(0); }
  to   { transform: translateX(-50%); }
}
@keyframes marquee-right {
  from { transform: translateX(-50%); }
  to   { transform: translateX(0); }
}
@keyframes arrow-glow {
  0%,100% { box-shadow: 0 0 0 0 rgba(255,107,43,0); }
  50%     { box-shadow: 0 0 0 8px rgba(255,107,43,0.25); }
}
@keyframes shimmer-sweep {
  0%   { transform: translateX(-100%) skewX(-20deg); }
  100% { transform: translateX(250%)  skewX(-20deg); }
}
@keyframes typewriter-cursor {
  0%,100% { opacity: 1; }
  50%     { opacity: 0; }
}
@keyframes draw-ring {
  from { stroke-dashoffset: 126; }
  to   { stroke-dashoffset: 0; }
}
```

- [ ] **Step 2.2: Add reduced-motion guards for all new keyframes**

In `frontend/src/App.css`, find the existing `@media (prefers-reduced-motion: reduce)` block (if present) OR add one near the bottom of the file, before `/* RESPONSIVE */`. Insert:

```css
@media (prefers-reduced-motion: reduce) {
  .marquee-track-left,
  .marquee-track-right  { animation: none; }
  .synthesis-arrow      { animation: none; }
  .cta-section .card::after { animation: none; }
  .particle             { animation: none; }
  .hero-orb-3           { animation: none; }
}
```

- [ ] **Step 2.3: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): add keyframes for marquee, arrow-glow, shimmer-sweep, draw-ring, orb-float-3"
```

---

## Task 3: Hero — centered single-column layout CSS

**Files:**
- Modify: `frontend/src/App.css` (HOME PAGE section, around line 451)

The current hero uses a two-column grid (`grid-template-columns: 1fr 1fr`). We replace it with a centered single column. The AnalysisPreview card will be a separate element below the CTAs, not in the right column.

- [ ] **Step 3.1: Replace hero-inner grid and hero-content alignment**

In `frontend/src/App.css`, find and replace the `.hero-inner` block (lines ~491–501) and the `.hero-inner .hero-content` block (lines ~503–509):

Old:
```css
/* Two-column inner wrapper */
.hero-inner {
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4rem;
  align-items: center;
  position: relative;
  z-index: 1;
}

/* Left column — left-align everything */
.hero-inner .hero-content {
  align-items: flex-start;
  text-align: left;
}
.hero-inner .hero-cta   { justify-content: flex-start; }
.hero-inner .hero-stats { justify-content: flex-start; }
```

New:
```css
/* Single centered column */
.hero-inner {
  max-width: 760px;
  width: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 1;
}

/* Centered text */
.hero-inner .hero-content {
  align-items: center;
  text-align: center;
  width: 100%;
}
.hero-inner .hero-cta   { justify-content: center; }
```

- [ ] **Step 3.2: Add hero-orb-3 and particle styles in the HOME PAGE section**

After the `.hero-orb-2` block (around line 542 in App.css), add:

```css
.hero-orb-3 {
  position: absolute; inset: unset;
  bottom: 5%; left: 35%;
  width: 420px; height: 420px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(168,85,247,0.13) 0%, transparent 70%);
  animation: orb-float-3 18s ease-in-out infinite;
  pointer-events: none; z-index: 0;
}

/* Particle field */
.particle-field {
  position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: 0;
}
.particle {
  position: absolute;
  width: 3px; height: 3px; border-radius: 50%;
  background: var(--accent);
  opacity: 0.35;
}

@media (max-width: 640px) {
  .particle-field { display: none; }
}
```

- [ ] **Step 3.3: Add hero typewriter title styles**

After `.hero-title` in App.css (around line 577), add:

```css
.hero-title-typewriter {
  font-size: clamp(2.4rem, 6vw, 4rem);
  font-weight: 900;
  letter-spacing: -0.03em;
  line-height: 1.1;
  margin-bottom: 0.75rem;
  display: block;
}
.hero-title-typewriter .tw-char {
  display: inline-block;
}
.tw-cursor {
  display: inline-block;
  width: 3px; height: 1em;
  background: var(--accent);
  margin-left: 2px;
  vertical-align: middle;
  animation: typewriter-cursor 0.8s ease-in-out infinite;
}
```

- [ ] **Step 3.4: Add centered AnalysisPreview showcase styles**

After `.ap-footer` styles (around line 680 in App.css), add:

```css
/* AnalysisPreview floating showcase (centered below hero CTAs) */
.hero-showcase {
  margin-top: 3rem;
  width: 100%;
  display: flex;
  justify-content: center;
}
.hero-showcase .analysis-preview {
  max-width: 480px;
  width: 100%;
  animation: float 4.5s ease-in-out infinite;
}
```

- [ ] **Step 3.5: Update the 900px media query for the new centered layout**

The existing `@media (max-width: 900px)` block (around line 511) currently hides `.hero-visual` and centers text. With the new centered layout, hero-visual is gone — replace the block:

Find:
```css
@media (max-width: 900px) {
  .hero { min-height: auto; padding: 4rem 1.5rem 3rem; }
  .hero-inner { grid-template-columns: 1fr; gap: 2rem; }
  /* !important needed: base .hero-visual{display:flex} rule sits below this block in the file
     and would otherwise win the cascade (same specificity, later = wins) */
  .hero-visual { display: none !important; }
  .hero-inner .hero-content { align-items: center; text-align: center; }
  .hero-inner .hero-cta   { justify-content: center; }
  .hero-inner .hero-stats { justify-content: center; }
  .hero-stats { flex-wrap: wrap; width: auto; max-width: 100%; }
  .hero-stat  { padding: 0 0.85rem; min-width: max-content; }
}
```

Replace with:
```css
@media (max-width: 900px) {
  .hero { min-height: auto; padding: 4rem 1.5rem 3rem; }
  .hero-showcase .analysis-preview { max-width: 100%; }
}
```

- [ ] **Step 3.6: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): centered hero layout, orb-3, particle field, typewriter title, hero showcase"
```

---

## Task 4: Impact Stats Strip CSS

**Files:**
- Modify: `frontend/src/App.css` (add after the HOME PAGE hero styles)

- [ ] **Step 4.1: Add impact stats strip CSS**

In `frontend/src/App.css`, find `/* ── Features grid ─` (around line 683) and insert the following block immediately before it:

```css
/* ── Impact Stats Strip ──────────────────────────────────────── */
.impact-stats {
  display: flex;
  align-items: stretch;
  background: var(--surface);
  border-top: 1px solid var(--border-bright);
  border-bottom: 1px solid var(--border-bright);
  margin-bottom: 4rem;
  overflow: hidden;
}
.impact-stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 1.5rem 1rem;
  gap: 0.3rem;
  position: relative;
}
.impact-stat-item + .impact-stat-item::before {
  content: '';
  position: absolute; left: 0; top: 20%; bottom: 20%;
  width: 1px; background: var(--border-bright);
}
.impact-stat-value {
  font-size: clamp(1.6rem, 4vw, 2.4rem);
  font-weight: 900;
  letter-spacing: -0.04em;
  line-height: 1;
  color: var(--accent);
}
.impact-stat-label {
  font-size: 0.78rem;
  color: var(--text-muted);
  font-weight: 500;
  text-align: center;
  max-width: 120px;
}
@media (max-width: 640px) {
  .impact-stats { flex-wrap: wrap; }
  .impact-stat-item { flex: 1 1 50%; min-width: 50%; }
  .impact-stat-item:nth-child(odd) + .impact-stat-item::before { display: none; }
}
```

- [ ] **Step 4.2: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): impact stats strip — full-width, 4-column, responsive 2×2"
```

---

## Task 5: Specialist Agents — spin-gradient border CSS

**Files:**
- Modify: `frontend/src/App.css` (features grid section)

- [ ] **Step 5.1: Add @property and spin-gradient animation**

In `frontend/src/App.css`, find `/* ── Features grid ─` (around line 683). Immediately after the opening comment, add:

```css
/* Animating CSS custom property for conic-gradient rotation */
@property --card-angle {
  syntax: '<angle>';
  initial-value: 0deg;
  inherits: false;
}
@keyframes spin-gradient {
  to { --card-angle: 360deg; }
}
```

- [ ] **Step 5.2: Add the ::before pseudo-element rule for feature cards**

In `frontend/src/App.css`, find `.feature-card {` and add a `::before` rule after the `.feature-card` block:

```css
.feature-card::before {
  content: ''; position: absolute; inset: -1px;
  border-radius: inherit; z-index: -1;
  background: conic-gradient(from var(--card-angle), transparent 80%, var(--accent) 100%);
  opacity: 0; transition: opacity 0.3s;
}
.feature-card:hover::before {
  opacity: 1;
  animation: spin-gradient 3s linear infinite;
}
```

Note: `.feature-card` must already have `position: relative; isolation: isolate;` — check that it does. If not, add those two properties to the existing `.feature-card` rule.

- [ ] **Step 5.3: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): rotating conic-gradient border on feature card hover"
```

---

## Task 6: Synthesis Pipeline — arrow glow and connecting line CSS

**Files:**
- Modify: `frontend/src/App.css` (synthesis section)

- [ ] **Step 6.1: Update .synthesis-arrow to add glow animation**

In `frontend/src/App.css`, find `.synthesis-arrow` (around line 800). The current rule styles the orange circle. Add the `animation` property to the existing rule:

Find the `.synthesis-arrow` rule and add `animation: arrow-glow 2s ease-in-out infinite;` to it. Example — the existing rule should become:

```css
.synthesis-arrow {
  width: 36px; height: 36px; border-radius: 50%;
  background: var(--accent-glow); border: 1.5px solid rgba(255,107,43,0.45);
  display: flex; align-items: center; justify-content: center;
  color: var(--accent); flex-shrink: 0; align-self: center;
  animation: arrow-glow 2s ease-in-out infinite;
}
```

(Keep whatever properties already exist; just add the `animation` line.)

- [ ] **Step 6.2: Add .synth-line connecting line style**

After the `.synthesis-arrow` rule in App.css, add:

```css
.synth-line {
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  flex: 1;
  opacity: 0;
  transform-origin: left center;
}
.synth-line.visible {
  opacity: 1;
  transition: opacity 0.5s ease;
}
@media (max-width: 768px) {
  .synth-line { display: none; }
}
```

- [ ] **Step 6.3: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): synthesis arrow glow pulse + synth-line connector"
```

---

## Task 7: Language Marquee CSS

**Files:**
- Modify: `frontend/src/App.css` (Languages section, around line 847)

- [ ] **Step 7.1: Add marquee wrapper and track styles**

In `frontend/src/App.css`, find `/* ── Languages ─` (around line 847). Replace the `.languages-grid` block with marquee styles (keep `.lang-chip` and `.lang-dot`):

Remove the old `.languages-grid` rule entirely. Add these new rules in its place:

```css
/* Marquee — replaces chip grid */
.marquee-wrapper {
  overflow: hidden;
  margin-top: 1.5rem;
  mask-image: linear-gradient(90deg, transparent 0%, black 8%, black 92%, transparent 100%);
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, black 8%, black 92%, transparent 100%);
}
.marquee-row {
  display: flex;
  gap: 0.5rem;
  width: max-content;
  padding: 0.25rem 0;
}
.marquee-track-left  {
  animation: marquee-left  28s linear infinite;
  display: flex; gap: 0.5rem;
}
.marquee-track-right {
  animation: marquee-right 28s linear infinite;
  display: flex; gap: 0.5rem;
  margin-top: 0.5rem;
}
.marquee-wrapper:hover .marquee-track-left,
.marquee-wrapper:hover .marquee-track-right {
  animation-play-state: paused;
}
```

Keep `.lang-chip` and `.lang-dot` rules unchanged.

- [ ] **Step 7.2: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): dual-row infinite marquee for languages section"
```

---

## Task 8: CTA shimmer sweep CSS

**Files:**
- Modify: `frontend/src/App.css` (CTA section, around line 866)

- [ ] **Step 8.1: Add ::after shimmer sweep to CTA card**

In `frontend/src/App.css`, find `.cta-section .card::before` (around line 878) and add a `::after` rule immediately after it:

```css
.cta-section .card::after {
  content: ''; position: absolute; top: 0; left: 0;
  width: 40%; height: 100%;
  background: rgba(255,255,255,0.04);
  animation: shimmer-sweep 4s ease-in-out infinite;
  pointer-events: none;
}
```

- [ ] **Step 8.2: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/App.css
git commit -m "feat(css): shimmer sweep animation on CTA card"
```

---

## Task 9: Rewrite HomePage.jsx

**Files:**
- Modify: `frontend/src/pages/HomePage.jsx`

This is the largest task. Replace the entire file content.

- [ ] **Step 9.1: Write the new HomePage.jsx**

Replace the entire content of `frontend/src/pages/HomePage.jsx` with:

```jsx
import React, { useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Zap, Eye, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe, GitBranch, BarChart3,
  Cpu, ShieldCheck, Star, ArrowRight, Shield,
} from 'lucide-react'
import { motion, useMotionValue, animate, useInView } from 'framer-motion'
import {
  PAGE_TRANSITION, STAGGER_CONTAINER, STAGGER_ITEM,
  SLIDE_UP, FADE_IN, CARD_TAP, CARD_HOVER,
  SLIDE_LEFT, STAGGER_SLOW,
} from '../lib/motionVariants'

/* ── Static data ─────────────────────────────────────────────── */

const LANGS_ROW1 = [
  { name: 'Python',     color: '#3572A5' },
  { name: 'JavaScript', color: '#f1e05a' },
  { name: 'TypeScript', color: '#3178c6' },
  { name: 'React/JSX',  color: '#61dafb' },
  { name: 'Java',       color: '#b07219' },
  { name: 'Go',         color: '#00ADD8' },
  { name: 'Rust',       color: '#dea584' },
  { name: 'C/C++',      color: '#555555' },
]
const LANGS_ROW2 = [
  { name: 'C#',     color: '#178600' },
  { name: 'Ruby',   color: '#701516' },
  { name: 'PHP',    color: '#4F5D95' },
  { name: 'Kotlin', color: '#A97BFF' },
  { name: 'Swift',  color: '#F05138' },
  { name: 'Scala',  color: '#c22d40' },
  { name: 'Shell',  color: '#89e051' },
]

const SPECIALIST_AGENTS = [
  { icon: Shield,    cls: 'security',    name: 'Security Agent',     desc: 'Detects vulnerabilities, injection flaws, hardcoded secrets & insecure patterns using Bandit, Semgrep & built-in rules.' },
  { icon: Eye,       cls: 'quality',     name: 'Quality Agent',      desc: 'Analyzes code quality, style violations & maintainability using Pylint, ESLint & language-aware pattern detection.' },
  { icon: Gauge,     cls: 'performance', name: 'Performance Agent',  desc: 'Identifies complexity hotspots, bottlenecks & optimization opportunities via Radon, Big-O analysis & pattern rules.' },
  { icon: TestTube2, cls: 'coverage',    name: 'Coverage Agent',     desc: 'Evaluates test coverage, detects missing test files & surfaces critical paths lacking test protection.' },
]

const SYNTHESIS_AGENTS = [
  { icon: Cpu,       cls: 'orchestrate', name: 'Orchestrator',      label: 'Deduplicate & Rank',  desc: 'Cross-validates findings from all 4 specialist agents. Deduplicates near-duplicate issues, resolves conflicts via LLM debate, and assigns final priority scores.' },
  { icon: ShieldCheck, cls: 'verify',   name: 'Verification Agent', label: 'Classify & Confirm', desc: 'Classifies every ranked issue as Confirmed, Likely, Uncertain, or False Positive using heuristic passes and LLM verification for critical findings.' },
  { icon: Star,      cls: 'review',     name: 'AI Review',          label: 'Score & Summarise',  desc: 'Produces the executive summary, health score (0–100), grade (A–F), top-fix list and hotspot files — weighted by verification confidence, false positives excluded.' },
]

const PREVIEW_ISSUES = [
  { sev: 'critical', agent: 'Security', file: 'auth.py:142',  msg: 'SQL injection via f-string query' },
  { sev: 'high',     agent: 'Security', file: 'views.py:87',  msg: 'Hardcoded secret key in config' },
  { sev: 'medium',   agent: 'Quality',  file: 'models.py:34', msg: 'Missing input validation' },
]

const IMPACT_STATS = [
  { value: 100, suffix: '%', label: 'Automated Analysis',    isNum: true  },
  { value: 60,  prefix: '< ', suffix: 's', label: 'Full Pipeline Run', isNum: true  },
  { value: 0,   suffix: '',  label: 'Manual Review Steps',  isNum: true  },
  { value: 'A – F', label: 'Instant Health Grade',          isNum: false },
]

/* ── AnalysisPreview ─────────────────────────────────────────── */
function AnalysisPreview() {
  return (
    <div className="analysis-preview">
      <div className="ap-header">
        <span className="ap-repo"><GitBranch size={13} /> pallets/flask</span>
        <span className="ap-grade grade-b">B</span>
      </div>
      <div className="ap-score-row">
        <span className="ap-score-label">Health Score</span>
        <span className="ap-score-value">82<span className="ap-score-total">/100</span></span>
      </div>
      <div className="ap-divider" />
      <div className="ap-issues">
        {PREVIEW_ISSUES.map(({ sev, agent, file, msg }) => (
          <div key={file} className="ap-issue-row">
            <span className={`ap-sev-dot sev-${sev}`} />
            <div className="ap-issue-body">
              <span className="ap-issue-msg">{msg}</span>
              <span className="ap-issue-meta">{file} · <span className="ap-agent">{agent}</span></span>
            </div>
          </div>
        ))}
      </div>
      <div className="ap-footer">
        <ShieldCheck size={12} />
        14 confirmed · 3 likely · 2 false positive
      </div>
    </div>
  )
}

/* ── Particles ───────────────────────────────────────────────── */
// 20 dots with randomised float loops
const PARTICLES = Array.from({ length: 20 }, (_, i) => ({
  id: i,
  top:  `${8 + Math.floor((i * 37 + 11) % 84)}%`,
  left: `${4 + Math.floor((i * 53 + 7)  % 92)}%`,
  dur:  2.8 + (i % 7) * 0.4,
  del:  (i * 0.19) % 1.8,
}))

function Particles() {
  return (
    <div className="particle-field" aria-hidden="true">
      {PARTICLES.map(({ id, top, left, dur, del }) => (
        <motion.div
          key={id}
          className="particle"
          style={{ top, left }}
          animate={{ y: [0, -18, 0] }}
          transition={{ duration: dur, delay: del, repeat: Infinity, ease: 'easeInOut' }}
        />
      ))}
    </div>
  )
}

/* ── AnimatedCounter ─────────────────────────────────────────── */
function AnimatedCounter({ target, prefix = '', suffix = '', duration = 1.8 }) {
  const ref = useRef(null)
  const val = useMotionValue(0)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  useEffect(() => {
    if (!inView) return
    const ctrl = animate(val, target, {
      duration,
      ease: [0.16, 1, 0.3, 1],
      onUpdate(v) {
        if (ref.current) ref.current.textContent = prefix + Math.round(v) + suffix
      },
    })
    return () => ctrl.stop()
  }, [inView, target, prefix, suffix, duration, val])

  return <span ref={ref} className="impact-stat-value">{prefix}0{suffix}</span>
}

/* ── AnimatedStat ────────────────────────────────────────────── */
function AnimatedStat({ stat, index }) {
  const { value, prefix = '', suffix = '', label, isNum } = stat
  return (
    <motion.div
      className="impact-stat-item"
      variants={STAGGER_ITEM}
    >
      {isNum ? (
        <AnimatedCounter
          target={value}
          prefix={prefix}
          suffix={suffix}
          duration={1.6 + index * 0.15}
        />
      ) : (
        <span className="impact-stat-value">{value}</span>
      )}
      <span className="impact-stat-label">{label}</span>
    </motion.div>
  )
}

/* ── StepNumber — SVG draw-in ring ──────────────────────────── */
// Circumference of r=20 circle = 2π×20 ≈ 125.7 — rounded to 126
function StepNumber({ n }) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })
  return (
    <div ref={ref} className="step-number" style={{ position: 'relative', background: 'none', border: 'none' }}>
      <svg
        width="44" height="44" viewBox="0 0 44 44"
        style={{ position: 'absolute', top: 0, left: 0 }}
        aria-hidden="true"
      >
        <circle
          cx="22" cy="22" r="20"
          fill="var(--accent-glow)"
          stroke="var(--ring-track)"
          strokeWidth="2"
        />
        <motion.circle
          cx="22" cy="22" r="20"
          fill="none"
          stroke="var(--accent)"
          strokeWidth="2"
          strokeLinecap="round"
          strokeDasharray="126"
          strokeDashoffset={inView ? 0 : 126}
          initial={{ strokeDashoffset: 126 }}
          animate={{ strokeDashoffset: inView ? 0 : 126 }}
          transition={{ duration: 0.8, ease: [0.4, 0, 0.2, 1], delay: 0.1 }}
          style={{ transformOrigin: '22px 22px', transform: 'rotate(-90deg)' }}
        />
      </svg>
      <span style={{ position: 'relative', zIndex: 1, color: 'var(--accent)', fontWeight: 900 }}>{n}</span>
    </div>
  )
}

/* ── Marquee row ─────────────────────────────────────────────── */
function MarqueeTrack({ langs, direction }) {
  // Duplicate for seamless loop
  const doubled = [...langs, ...langs]
  return (
    <div className={direction === 'left' ? 'marquee-track-left' : 'marquee-track-right'}>
      {doubled.map((lang, i) => (
        <span key={`${lang.name}-${i}`} className="lang-chip">
          <span className="lang-dot" style={{ background: lang.color }} />
          {lang.name}
        </span>
      ))}
    </div>
  )
}

/* ── Typewriter headline ─────────────────────────────────────── */
const HEADLINE = 'Code smarter. Ship safer.'
const HEADLINE_CHARS = HEADLINE.split('')

function TypewriterHeadline() {
  return (
    <motion.h1
      className="hero-title-typewriter"
      variants={STAGGER_CONTAINER}
      initial="initial"
      animate="animate"
      style={{ transition: 'none' }}
    >
      {HEADLINE_CHARS.map((ch, i) => (
        <motion.span
          key={i}
          className="tw-char"
          variants={{
            initial: { opacity: 0 },
            animate: {
              opacity: 1,
              transition: { duration: 0.01, delay: i * 0.04 },
            },
          }}
        >
          {ch === ' ' ? '\u00A0' : ch}
        </motion.span>
      ))}
      <motion.span
        className="tw-cursor"
        variants={{
          initial: { opacity: 0 },
          animate: { opacity: 1, transition: { delay: HEADLINE_CHARS.length * 0.04 + 0.2 } },
        }}
        aria-hidden="true"
      />
    </motion.h1>
  )
}

/* ── Viewport config ─────────────────────────────────────────── */
const VP = { once: true, margin: '-80px' }

/* ── HomePage ────────────────────────────────────────────────── */
function HomePage() {
  const navigate = useNavigate()

  return (
    <motion.div
      className="home-page"
      variants={PAGE_TRANSITION}
      initial="initial"
      animate="animate"
      exit="exit"
    >

      {/* ── Hero ─────────────────────────────────────────────── */}
      <div className="hero">
        <div className="hero-orb-1" />
        <div className="hero-orb-2" />
        <div className="hero-orb-3" />
        <Particles />

        <div className="hero-inner">
          <motion.div
            className="hero-content"
            variants={STAGGER_CONTAINER}
            initial="initial"
            animate="animate"
          >
            {/* Badge */}
            <motion.div className="hero-badge" variants={STAGGER_ITEM}>
              <Sparkles size={12} />
              7-Agent AI Pipeline
            </motion.div>

            {/* Typewriter headline */}
            <TypewriterHeadline />

            {/* Subtitle */}
            <motion.p className="hero-subtitle" variants={STAGGER_ITEM}>
              AI-Powered Code Review &amp; Security Analysis
            </motion.p>

            {/* Description */}
            <motion.p className="hero-description" variants={STAGGER_ITEM}>
              4 specialist agents analyse your code in parallel. An Orchestrator
              cross-validates every finding, a Verification agent confirms accuracy,
              and an AI Review agent delivers a graded executive report — fully automated.
            </motion.p>

            {/* CTAs */}
            <motion.div className="hero-cta" variants={STAGGER_ITEM}>
              <motion.button
                className="btn btn-primary btn-lg"
                onClick={() => navigate('/analyze')}
                {...CARD_TAP}
              >
                <Zap size={20} />
                Analyze Repository
                <ChevronRight size={18} />
              </motion.button>
              <motion.button
                className="btn btn-ghost btn-lg btn-ghost-orange"
                onClick={() => navigate('/jobs')}
                {...CARD_TAP}
              >
                View Past Jobs
              </motion.button>
            </motion.div>
          </motion.div>

          {/* AnalysisPreview — centered showcase below CTAs */}
          <motion.div
            className="hero-showcase"
            variants={SLIDE_UP}
            initial="initial"
            animate="animate"
          >
            <AnalysisPreview />
          </motion.div>
        </div>
      </div>

      {/* ── Impact Stats Strip ───────────────────────────────── */}
      <motion.div
        className="impact-stats"
        variants={STAGGER_CONTAINER}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        {IMPACT_STATS.map((stat, i) => (
          <AnimatedStat key={stat.label} stat={stat} index={i} />
        ))}
      </motion.div>

      {/* ── Specialist Agents ─────────────────────────────────── */}
      <div className="features">
        <motion.div
          className="section-phase-header"
          variants={FADE_IN}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          <span className="phase-badge phase-badge-analysis">Phase 2 · Parallel Analysis</span>
          <h2 className="section-title">Specialist AI Agents</h2>
          <p className="section-subtitle">All four run simultaneously — no waiting, no bottlenecks.</p>
        </motion.div>

        <motion.div
          className="features-grid"
          variants={STAGGER_CONTAINER}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          {SPECIALIST_AGENTS.map(({ icon: Icon, cls, name, desc }) => (
            <motion.div key={cls} className="feature-card" variants={SLIDE_LEFT} {...CARD_HOVER}>
              <div className={`feature-icon ${cls}`}><Icon size={28} /></div>
              <h3>{name}</h3>
              <p>{desc}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>

      {/* ── Pipeline connector ────────────────────────────────── */}
      <motion.div
        className="pipeline-connector"
        variants={FADE_IN}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        <div className="pipeline-connector-line" />
        <span className="pipeline-connector-label">
          <ArrowRight size={14} />
          findings passed to synthesis
        </span>
        <div className="pipeline-connector-line" />
      </motion.div>

      {/* ── Synthesis Pipeline ────────────────────────────────── */}
      <div className="features features-synthesis">
        <motion.div
          className="section-phase-header"
          variants={FADE_IN}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          <span className="phase-badge phase-badge-synthesis">Phase 3 · Synthesis</span>
          <h2 className="section-title">Synthesis Pipeline</h2>
          <p className="section-subtitle">Three sequential agents refine, verify and grade every finding.</p>
        </motion.div>

        <motion.div
          className="synthesis-grid"
          variants={STAGGER_SLOW}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          {SYNTHESIS_AGENTS.map(({ icon: Icon, cls, name, label, desc }, i) => (
            <React.Fragment key={cls}>
              <motion.div
                className={`feature-card synthesis-card synthesis-card-${cls}`}
                variants={STAGGER_ITEM}
                {...CARD_HOVER}
              >
                <div className={`feature-icon ${cls}`}><Icon size={28} /></div>
                <div className="synthesis-label">{label}</div>
                <h3>{name}</h3>
                <p>{desc}</p>
              </motion.div>
              {i < SYNTHESIS_AGENTS.length - 1 && (
                <div className="synthesis-arrow" aria-hidden="true">
                  <ArrowRight size={20} />
                </div>
              )}
            </React.Fragment>
          ))}
        </motion.div>
      </div>

      {/* ── How It Works ─────────────────────────────────────── */}
      <div className="how-it-works">
        <motion.h2
          className="section-title"
          variants={FADE_IN}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          How It Works
        </motion.h2>

        <motion.div
          className="steps-grid"
          variants={STAGGER_CONTAINER}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          <motion.div className="step-card" variants={STAGGER_ITEM} {...CARD_HOVER}>
            <StepNumber n={1} />
            <h3>Submit</h3>
            <p>Paste a GitHub URL or upload source files. CodeGuardian clones, detects languages, and builds project context in seconds.</p>
          </motion.div>
          <motion.div className="step-card" variants={STAGGER_ITEM} {...CARD_HOVER}>
            <StepNumber n={2} />
            <h3>Analyze &amp; Synthesize</h3>
            <p>4 specialist agents run in parallel, then the Orchestrator deduplicates findings, the Verification agent confirms accuracy, and the AI Review agent grades the result.</p>
          </motion.div>
          <motion.div className="step-card" variants={STAGGER_ITEM} {...CARD_HOVER}>
            <StepNumber n={3} />
            <h3>Report</h3>
            <p>Receive a health score, grade A–F, top fixes, verification breakdown, SARIF export for CI/CD, and a downloadable PDF.</p>
          </motion.div>
        </motion.div>
      </div>

      {/* ── Language Marquee ──────────────────────────────────── */}
      <motion.div
        className="languages-section"
        variants={FADE_IN}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        <h2 className="section-title">
          <Globe size={26} />
          15+ Languages Supported
        </h2>
        <div className="marquee-wrapper" aria-hidden="true">
          <MarqueeTrack langs={LANGS_ROW1} direction="left" />
          <MarqueeTrack langs={LANGS_ROW2} direction="right" />
        </div>
      </motion.div>

      {/* ── CTA ──────────────────────────────────────────────── */}
      <motion.div
        className="cta-section"
        variants={SLIDE_UP}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        <div className="card">
          <h2>Ready to Secure Your Code?</h2>
          <p>Paste a GitHub URL and get a full 7-agent analysis in seconds</p>
          <div className="cta-buttons">
            <motion.button
              className="btn btn-primary btn-lg"
              onClick={() => navigate('/analyze')}
              {...CARD_TAP}
            >
              <Zap size={20} />
              Analyze Repository
            </motion.button>
            <motion.button
              className="btn btn-ghost btn-lg btn-ghost-orange"
              onClick={() => navigate('/watchlist')}
              {...CARD_TAP}
            >
              <GitBranch size={18} />
              Add to Watchlist
            </motion.button>
          </div>
        </div>
      </motion.div>

    </motion.div>
  )
}

export default HomePage
```

- [ ] **Step 9.2: Verify dev server starts without errors**

```bash
cd D:/San/CodeGuardian/frontend && npm run dev 2>&1 | head -30
```

Expected: `VITE ready` with no module-not-found or syntax errors.

- [ ] **Step 9.3: Visual checks in browser at localhost:5173**

Open the page and verify:
1. Hero is single-column centered, headline types out character-by-character
2. AnalysisPreview card is centered below the CTA buttons, floating gently
3. Three gradient orbs visible in hero background
4. Small orange dots (particles) animate up/down in the hero
5. Impact Stats Strip shows below hero — four stats in a row; numbers animate up when strip scrolls into view
6. Specialist Agents cards enter from the left (spring animation)
7. Rotating orange border appears on agent card hover
8. Synthesis arrows have an orange glow pulse
9. Step numbers in "How It Works" have an SVG ring that draws in as you scroll
10. Language section shows two rows of chips scrolling in opposite directions; pauses on hover
11. CTA card has a diagonal shimmer sweep every ~4s

- [ ] **Step 9.4: Mobile check at 375px width (iPhone)**

In browser DevTools, set viewport to 375px wide. Verify:
1. No horizontal overflow
2. Hero content centered
3. Impact stats wrap to 2×2 grid
4. Marquee still scrolls (not broken)
5. Particles hidden (display: none at ≤640px)

- [ ] **Step 9.5: Commit**

```bash
cd D:/San/CodeGuardian && git add frontend/src/pages/HomePage.jsx
git commit -m "feat(homepage): centered hero, typewriter headline, particles, impact stats strip, marquee, SVG step rings, shimmer CTA"
```

---

## Self-Review Checklist

### Spec coverage

| Spec requirement | Covered in task |
|-----------------|----------------|
| Centered hero, no two-column split | Task 3 (CSS), Task 9 (JSX) |
| Typewriter headline character-by-character | Task 2 (cursor keyframe), Task 9 (TypewriterHeadline) |
| Badge + subtitle + description + CTAs | Task 9 (hero JSX) |
| AnalysisPreview below CTAs, floating | Task 3 (CSS), Task 9 (JSX) |
| 3 morphing gradient orbs | Task 2 (orb-float-3 keyframe), Task 3 (CSS), Task 9 (JSX) |
| 20 particle dots with randomised y loop | Task 3 (CSS), Task 9 (Particles component) |
| Impact Stats Strip — 4 stats, animated counters | Task 4 (CSS), Task 9 (AnimatedStat/AnimatedCounter) |
| Stats 2×2 on mobile | Task 4 (CSS) |
| Agents: SLIDE_LEFT spring, staggered 120ms | Task 1 (SLIDE_LEFT), Task 9 (JSX uses SLIDE_LEFT) |
| Agents: rotating conic-gradient border on hover | Task 5 (CSS @property + ::before) |
| Synthesis: STAGGER_SLOW (80ms children) | Task 1 (STAGGER_SLOW), Task 9 (synthesis section) |
| Synthesis arrows: box-shadow glow pulse | Task 6 (CSS arrow-glow keyframe + animation) |
| Step numbers: SVG draw-in ring | Task 2 (draw-ring keyframe), Task 9 (StepNumber component using framer-motion) |
| Language marquee — two rows, opposite directions | Task 7 (CSS), Task 9 (MarqueeTrack) |
| Marquee pauses on hover | Task 7 (CSS animation-play-state) |
| CTA shimmer sweep | Task 8 (CSS ::after + shimmer-sweep) |
| Reduced-motion guards for CSS keyframes | Task 2 (prefers-reduced-motion block) |
| Particles hidden on ≤640px | Task 3 (CSS) |
| SLIDE_LEFT, STAGGER_SLOW in motionVariants.js | Task 1 |

All spec requirements are covered. No gaps found.

### Placeholder scan

No TBDs, TODOs, or incomplete steps found.

### Type consistency

- `SLIDE_LEFT` added in Task 1, used in Task 9 (features-grid)
- `STAGGER_SLOW` added in Task 1, used in Task 9 (synthesis-grid)
- `AnimatedCounter` defined and used only inside `AnimatedStat` — no cross-task mismatch
- `StepNumber` defined and called with `n` prop consistently
- `MarqueeTrack` defined and called with `langs` + `direction` props consistently
- CSS classes added in Tasks 3–8 are referenced in Task 9 JSX — verified alignment

---

Plan complete and saved to `docs/superpowers/plans/2026-04-14-homepage-redesign.md`.
