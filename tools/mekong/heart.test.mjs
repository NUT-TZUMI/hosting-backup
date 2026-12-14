import test from 'node:test';
import assert from 'node:assert/strict';
import { createHeart } from './heart.mjs';

function frame(w, ...args) {
  const rgba = new Uint8ClampedArray(w * w * 5 / 2);
  const draw = createHeart(w, w * 5 / 8, rgba);
  draw(...args);
  return rgba;
}

test('reject mismatched buffers and oversized layouts before rendering', () => {
  for (const w of [0, -40, 321, 3000, NaN, 800]) {
    assert.throws(() => createHeart(w, w * 5 / 8, new Uint8ClampedArray(16)), RangeError);
  }
});

test('the same time yields the same image after a user interaction', () => {
  const expected = frame(480, 0);
  const actual = new Uint8ClampedArray(expected.length);
  const draw = createHeart(480, 300, actual);
  draw(3, .32, .1, .2);
  draw(0);
  assert.deepEqual(actual, expected);
});

test('independent time, perspective and tap responses', () => {
  const still = frame(480, 1);
  for (const args of [[2], [1, .45], [1, 0, .12], [1, 0, 0, .33]]) {
    let changed = 0;
    const other = frame(480, ...args);
    for (let i = 0; i < still.length; i++) if (Math.abs(still[i] - other[i]) > 8) changed++;
    assert.ok(changed > 3000);
  }
});

test('loop boundary is continuous', () => {
  const start = frame(480, 0), end = frame(480, 12);
  const error = end.reduce((sum, value, i) => sum + Math.abs(value - start[i]), 0);
  assert.ok(error / start.length < 0.01);
});

for (const width of [384, 960]) {
  test('visible blue and ruby lobes, bright river and solid opacity at width ' + width, () => {
    const data = frame(width, 1.25);
    let blue = 0, red = 0, water = 0;
    for (let i = 0; i < data.length; i += 4) {
      const r = data[i], g = data[i + 1], b = data[i + 2];
      const x = (i / 4 % width) / width, y = i / data.length;
      if (x < .5 && y < .75 && b > 180 && b > r + 90) blue++;
      if (x > .5 && y < .75 && r > 150 && r > b + 60) red++;
      if (y > .78 && y < .88 && g > 140) water++;
      assert.equal(data[i + 3], 255);
    }
    assert.ok(blue > data.length * .003 && red > data.length * .002 && water > 20);
  });
}
