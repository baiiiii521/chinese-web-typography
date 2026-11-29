/* ==========================================================================
   apple-motion.js — the maths behind "fluid" Apple-style interaction
   Zero dependencies. ES module, also usable as a plain <script type="module">.
   Formulas and defaults from emilkowalski/skills apple-design (MIT),
   which translates Apple's WWDC "Designing Fluid Interfaces" (2018).

   Exports:
     project(v, deceleration)        momentum projection (px)
     rubberband(overshoot, dim)      soft boundary resistance
     spring({...})                   interruptible, velocity-aware spring
     trackDrag(el, {...})            pointer 1:1 drag with velocity handoff
   ========================================================================== */

/** Momentum projection: where a flick would come to rest. */
export function project(velocity, deceleration = 0.998) {
  return (velocity / 1000) * deceleration / (1 - deceleration);
}

/** Progressive resistance past a boundary — never a hard stop. */
export function rubberband(overshoot, dimension, constant = 0.55) {
  return (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));
}

/**
 * Apple-parameterised spring.
 * @param {object} o
 * @param {number} [o.from=0]      start value (use the *current* on-screen value on interrupt)
 * @param {number} [o.to=0]        target value
 * @param {number} [o.velocity=0]  initial velocity in px/s (hand off the gesture's)
 * @param {number} [o.response=0.4] seconds to reach target; lower = snappier
 * @param {number} [o.dampingRatio=1] 1 = no overshoot, <1 bounces
 * @param {(x:number,v:number)=>void} [o.onUpdate]
 * @param {()=>void} [o.onRest]
 * @param {number} [o.precision=0.5] rest threshold in px
 */
export function spring({
  from = 0, to = 0, velocity = 0, response = 0.4, dampingRatio = 1,
  onUpdate, onRest, restDelta = 0.5, restSpeed = 10,
} = {}) {
  if (!(response > 0)) throw new RangeError('spring: response must be > 0');
  const omega = (2 * Math.PI) / response;   // mass is always 1
  const stiffness = omega * omega;
  const damping = 2 * dampingRatio * omega;

  let x = from;
  let v = velocity;
  let target = to;
  let last = performance.now();
  let raf = 0;
  let running = true;
  let acc = 0;
  const STEP = 1 / 1000; // fixed sub-step: keeps the damping ratio honest at any frame rate

  const integrate = (dt) => {
    const a = -stiffness * (x - target) - damping * v;
    v += a * dt;
    x += v * dt;
  };

  const tick = (now) => {
    // clamp so a background tab doesn't spiral; sub-step so 30fps and 120fps agree
    let dt = Math.min((now - last) / 1000, 1 / 15);
    last = now;
    acc += dt;
    while (acc >= STEP) {
      integrate(STEP);
      acc -= STEP;
    }
    onUpdate?.(x, v);
    // px for distance, px/s for speed: one shared threshold would keep the
    // animation running long after it is visually at rest.
    if (Math.abs(v) < restSpeed && Math.abs(x - target) < restDelta) {
      running = false;
      onUpdate?.(target, 0);
      onRest?.();
      return;
    }
    raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick);

  return {
    /** Re-target mid-flight; pass velocity to blend instead of hard-cutting. */
    setTarget(next, nextVelocity) {
      target = next;
      if (nextVelocity !== undefined) v = nextVelocity;
      if (!running) {
        running = true;
        last = performance.now();
        raf = requestAnimationFrame(tick);
      }
    },
    stop() {
      running = false;
      cancelAnimationFrame(raf);
    },
    get value() { return x; },
  };
}

/**
 * 1:1 pointer drag with grab offset, velocity history and release handoff.
 * Calls onEnd with {offset, velocity} where velocity is px/s along the axis.
 *
 * @param {HTMLElement} el
 * @param {object} o
 * @param {'x'|'y'} [o.axis='y']
 * @param {(offset:number, velocity:number)=>void} [o.onMove]
 * @param {(info:{offset:number, velocity:number})=>void} [o.onEnd]
 * @param {(e:PointerEvent)=>boolean} [o.canStart]
 */
export function trackDrag(el, { axis = 'y', onMove, onEnd, canStart } = {}) {
  let start = 0;
  let grab = 0;
  let active = false;
  let activeId = null;
  let lastDelta = 0;
  let lastPos = 0;
  const history = [];   // {t, pos}

  const posOf = (e) => (axis === 'y' ? e.clientY : e.clientX);

  const down = (e) => {
    if (e.button !== undefined && e.button !== 0) return;   // left button / touch only
    if (canStart && !canStart(e)) return;
    active = true;
    activeId = e.pointerId;
    start = posOf(e);
    lastPos = start;
    const rect = el.getBoundingClientRect();
    // distance from the element's top/left to the grab point: keeps the element
    // glued where the user grabbed it instead of snapping to its centre
    grab = start - (axis === 'y' ? rect.top : rect.left);
    lastDelta = 0;
    history.length = 0;
    history.push({ t: performance.now(), pos: start });
    try { el.setPointerCapture?.(e.pointerId); } catch { /* synthetic pointer */ }
    el.style.cursor = 'grabbing';
  };

  const move = (e) => {
    if (!active || e.pointerId !== activeId) return;        // ignore a second finger
    const p = posOf(e);
    lastPos = p;
    lastDelta = p - start;
    history.push({ t: performance.now(), pos: p });
    if (history.length > 6) history.shift();
    onMove?.(lastDelta, velocity());
  };

  const velocity = () => {
    if (history.length < 2) return 0;
    const a = history[0], b = history[history.length - 1];
    const dt = (b.t - a.t) / 1000;
    return dt > 0 ? (b.pos - a.pos) / dt : 0;
  };

  const up = (e) => {
    if (!active || (e.pointerId !== undefined && e.pointerId !== activeId)) return;
    active = false;
    activeId = null;
    el.style.cursor = '';
    // Freeze the velocity at release: if the finger stopped moving 0.5s before
    // lifting, the last sample must not report the old flick.
    history.push({ t: performance.now(), pos: lastPos });
    onEnd?.({ offset: lastDelta, grab, velocity: velocity() });
  };

  el.addEventListener('pointerdown', down);
  window.addEventListener('pointermove', move);
  window.addEventListener('pointerup', up);
  window.addEventListener('pointercancel', up);

  return () => {
    el.style.cursor = '';
    el.removeEventListener('pointerdown', down);
    window.removeEventListener('pointermove', move);
    window.removeEventListener('pointerup', up);
    window.removeEventListener('pointercancel', up);
  };
}
