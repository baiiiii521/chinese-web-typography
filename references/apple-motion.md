# Apple Motion & Materials

Source: [`emilkowalski/skills` → `skills/apple-design`](https://github.com/emilkowalski/skills/tree/main/skills/apple-design)
(MIT, ★61k, checked 2026-11-29). It distils Apple's WWDC talks — *Designing Fluid
Interfaces* (2018), *The Details of UI Typography* (2020), *Principles of Great Design*
(2026) — into web-platform rules. This file keeps the parts a static page still needs:
materials, size-aware type, reduced-motion, and the motion contract when a component
does move. `templates/apple-motion.js` implements the maths.

## The one-line thesis

An interface feels alive when motion **starts from the current on-screen value**,
**inherits the user's velocity**, **projects momentum forward**, and **can be grabbed and
reversed at any instant**. Everything below follows from that.

## Type is size-aware (the rule we were missing)

Apple's typography talk, translated:

- **Tracking is size-specific.** Large display text needs negative tracking (letters read
  too far apart as they grow); small text needs slightly positive tracking for
  legibility. A single `letter-spacing` value is wrong somewhere in the ramp.
- **Leading moves inversely to size.** Tight on display, looser on body.
- **Build hierarchy from weight + size + leading as a set**, not size alone.
- **Respect the user's text size**: space in `rem`/`em`, not fixed `px`.
- **Default to the system font**; it ships optical sizing and tracking tables.

Practical ramp for Latin runs (Chinese stays at 0 — see the parent skill):

| Size | Tracking | Leading |
|---|---|---|
| 48px+ | `-0.02em` | 1.05–1.1 |
| 28–40px | `-0.01em` | 1.15–1.25 |
| 17–24px | `0` | 1.4–1.5 |
| ≤14px | `+0.01em` | 1.4–1.5 |

## Materials — translucency carries hierarchy

- Build navs, toolbars and sheets as **translucent layers with content scrolling
  underneath**, not opaque bars that eat a strip.
- **Weight encodes hierarchy**: darker/heavier separates structure (sidebar); lighter
  draws attention (button). **Never stack a light translucent surface on another** —
  legibility collapses.
- **Bigger surface = thicker material**: stronger blur, deeper shadow than a chip.
- **Dim to focus, separate to keep flow.** Modal task → scrim + push back. Parallel
  panel → translucency and offset, no scrim.
- **Vibrancy**: over blur, don't use flat grey text — raise contrast and weight slightly.
  Put colour on a solid layer, never on the translucent foreground.
- **Scroll edge effects, not hard dividers**: fade a small blur/gradient mask where
  content meets floating chrome, only where they actually overlap.
- **Materialise, don't just fade**: animate blur radius and scale together, so glass
  reads as a material arriving.

```css
.toolbar {
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(20px) saturate(180%);
  border-top: 1px solid rgba(255, 255, 255, 0.4); /* bright edge = light on the material */
}
```

## Springs, in Apple's vocabulary

Apple replaced mass/stiffness/damping with two designer parameters:

- **Damping ratio** — overshoot. `1.0` = critically damped, no bounce. `<1.0` bounces.
- **Response** — seconds to reach the target. Not a duration; settle time emerges.

| Interaction | Damping | Response |
|---|---|---|
| Move / reposition | 1.0 | 0.4 |
| Rotation | 0.8 | 0.4 |
| Drawer / sheet | 0.8 | 0.3 |

Default to `1.0`; add bounce **only when the gesture carried momentum**. A menu that
faded in should not overshoot; a card you flicked should.

## The four numbers that make a gesture feel real

1. **Response on pointer-down**, not on release. Feedback must be continuous during the
   gesture, never only at the end.
2. **1:1 tracking with the grab offset** — never snap to the element's centre on grab.
3. **Velocity handoff** — hand the release velocity to the spring:
   `relative = gestureVelocity / (target − current)` when the API wants a normalised value.
4. **Momentum projection** — pick the target from where the gesture was *going*:

```js
project(v, d = 0.998) = (v / 1000) * d / (1 - d)
target = nearestSnap(current + project(releaseVelocity))
```

`v²/(2·decel)` from the physics textbook is **not** what Apple ships; use the
exponential-decay form. Deceleration ≈ `0.998` normal, `0.99` snappy.

## Interruptibility (the single most important rule)

- Never lock input during a transition.
- Animate from the **presentation value** (what's on screen), never the target value.
- Avoid CSS transitions/keyframes for gesture-driven motion — they cannot be grabbed and
  reversed. Springs re-target from the current value.
- Blend velocity on reversal; a hard re-target reads as a brick wall.
- Decompose 2D motion into independent X and Y springs.

## Boundaries and paths

- **Rubber-band at edges**, don't hard-stop:
  `out = (overshoot * dim * 0.55) / (dim + 0.55 * |overshoot|)`
- **Symmetric paths**: if it entered from the right, it exits right.
- **Anchor to the source**: `transform-origin` at the trigger, so the spatial
  relationship is obvious.
- **Hint in the direction of travel**: in-between frames should point at the outcome.

## Gesture feel checklist

- Tap: highlight on pointer-**down**, commit on up, ~10px hysteresis, cancel by dragging away.
- Drag: ~10px threshold before committing to an axis, then 1:1.
- Detect plausible gestures in parallel, cancel losers once intent is clear.
- Animate only `transform` and `opacity`; add `will-change` only after measuring.

## Accessibility: three signals, three responses

```css
@media (prefers-reduced-motion: reduce) {
  .sheet { transition: opacity 200ms ease; transform: none !important; }
}
@media (prefers-reduced-transparency: reduce) {
  .toolbar { background: #fff; backdrop-filter: none; }
}
@media (prefers-contrast: more) {
  .card { border-color: #000; background: #fff; }
}
```

Reduced motion is not "no feedback" — it is a gentler, non-vestibular equivalent
(cross-fade instead of slide). Avoid full-viewport motion, ~0.2 Hz loops, and abrupt
brightness jumps.

## The eight principles (review vocabulary)

Purpose · Agency · Responsibility · Familiarity · Flexibility · Simplicity (not
minimalism) · Craft · Delight.

Use them to name a critique instead of saying "feels off": "this breaks Familiarity —
the close button moved"; "that is minimalism, not Simplicity — everything is buried in
one panel".

## What applies to a static page, and what does not

Applies: materials, size-aware type, reduced-motion/transparency/contrast, focus states,
press feedback on pointer-down, spatial consistency, craft-level alignment.

Does not apply without a gesture: spring values, momentum projection, rubber-banding,
velocity handoff. Do not bolt a drag interaction onto a marketing page to "add Apple
feel" — it is the fastest way to make the page feel cheap.

## Attribution

Rules above are condensed from `emilkowalski/skills` (MIT). The upstream skill is worth
reading in full when the task is a real gesture-driven component: sheets, carousels,
swipe-to-dismiss, drag-and-drop.
