/**
 * Shared Framer Motion variants — CodeGuardian
 *
 * Duration rules (project rules + ui-ux-pro-max §7):
 *   enter  ≤ 300 ms   tween ease-out for layout; spring for interactive
 *   exit   ≤ 200 ms   (~65% of enter duration)
 *   stagger 30–50 ms  per child
 *
 * Reduced-motion is handled at the App root via
 * <MotionConfig reducedMotion="user"> — Framer Motion collapses all
 * animations to instant when the OS preference is set. No per-variant
 * guards are needed.
 */

/** Page-level enter / exit — slide + fade */
export const PAGE_TRANSITION = {
  initial: { opacity: 0, y: 14 },
  animate: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.25, ease: [0.25, 0.1, 0.25, 1] },
  },
  exit: {
    opacity: 0,
    y: -8,
    transition: { duration: 0.16, ease: [0.4, 0, 1, 1] },
  },
}

/** Simple opacity fade — sections, overlays, empty/error states */
export const FADE_IN = {
  initial: { opacity: 0 },
  animate: { opacity: 1, transition: { duration: 0.25, ease: 'easeOut' } },
  exit:    { opacity: 0, transition: { duration: 0.15 } },
}

/** Slide up + fade — standalone panels, cards */
export const SLIDE_UP = {
  initial: { opacity: 0, y: 20 },
  animate: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.28, ease: [0.25, 0.1, 0.25, 1] },
  },
  exit: {
    opacity: 0,
    y: 8,
    transition: { duration: 0.18 },
  },
}

/** Parent container — propagates timing to direct motion children */
export const STAGGER_CONTAINER = {
  initial: {},
  animate: {
    transition: { staggerChildren: 0.045, delayChildren: 0 },
  },
}

/** Child item — use inside STAGGER_CONTAINER */
export const STAGGER_ITEM = {
  initial: { opacity: 0, y: 16 },
  animate: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.28, ease: [0.25, 0.1, 0.25, 1] },
  },
}

/** Spring tap feedback — interactive card press */
export const CARD_TAP = {
  whileTap: { scale: 0.97, transition: { type: 'spring', stiffness: 400, damping: 20 } },
}

/** Fast stagger container — language chips, tag lists (25 ms per child) */
export const CHIP_STAGGER = {
  initial: {},
  animate: { transition: { staggerChildren: 0.025, delayChildren: 0 } },
}

/** Chip item — used inside CHIP_STAGGER */
export const CHIP_ITEM = {
  initial: { opacity: 0, scale: 0.88 },
  animate: {
    opacity: 1,
    scale: 1,
    transition: { duration: 0.2, ease: [0.25, 0.1, 0.25, 1] },
  },
}

/** Chip hover + tap — language chips, tag pills */
export const CHIP_HOVER = {
  whileHover: {
    y: -2,
    borderColor: 'rgba(255,255,255,0.24)',
    transition: { type: 'spring', stiffness: 500, damping: 28 },
  },
  whileTap: { scale: 0.95, transition: { type: 'spring', stiffness: 600, damping: 25 } },
}

/** Feature/synthesis card hover lift */
export const CARD_HOVER = {
  whileHover: {
    y: -4,
    transition: { type: 'spring', stiffness: 320, damping: 24 },
  },
}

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
