// Motion maths regression tests. Run: node scripts/test_motion.mjs
import assert from 'node:assert/strict';

globalThis.requestAnimationFrame = (cb) => setTimeout(() => cb(performance.now()), 16);
globalThis.cancelAnimationFrame = (id) => clearTimeout(id);

const { project, rubberband, spring } = await import(
  new URL('../templates/apple-motion.js', import.meta.url)
);

const run = (opts) => new Promise((resolve) => {
  let peak = -Infinity;
  spring({
    from: 0,
    to: 100,
    ...opts,
    onUpdate: (x) => { peak = Math.max(peak, x); },
    onRest: () => resolve(peak),
  });
});

let pass = 0;
const ok = (name, fn) => { fn(); pass++; console.log('  ok  ' + name); };

ok('project matches Apple exponential decay', () => {
  assert.ok(Math.abs(project(1000) - 499) < 1e-6);
  assert.ok(Math.abs(project(-2000, 0.99) - -198) < 1e-6);
});

ok('rubberband resists progressively and never exceeds the dimension', () => {
  assert.equal(rubberband(0, 300), 0);
  assert.ok(rubberband(100, 300) > rubberband(50, 300));
  assert.ok(rubberband(10000, 300) < 300);
});

const critical = await run({ response: 0.4, dampingRatio: 1 });
assert.ok(critical <= 100.05, `critically damped must not overshoot, got ${critical}`);

const bouncy = await run({ response: 0.4, dampingRatio: 0.8 });
assert.ok(bouncy > 100.4 && bouncy < 103, `0.8 should overshoot ~1.5%, got ${bouncy}`);

const kicked = await run({ response: 0.4, dampingRatio: 1, velocity: 3000 });
assert.ok(kicked > bouncy, `initial velocity must carry through, got ${kicked}`);

ok('spring rejects a non-positive response', () => {
  assert.throws(() => spring({ response: 0 }), RangeError);
  assert.throws(() => spring({ response: -0.3 }), RangeError);
});

console.log(`  ok  springs: critical=${critical.toFixed(2)} bouncy=${bouncy.toFixed(2)} kicked=${kicked.toFixed(2)}`);
console.log(`\n${pass + 3} passed`);
