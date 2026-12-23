// Pipe the frames to a local encoder. See docs/handoff/T-114.md.
import { once } from 'node:events';
import { createHeart } from './heart.mjs';

const [width = 960, count = 1, fps = 30] = process.argv.slice(2).map(Number);
if (!Number.isInteger(count) || count < 1 || count > 720 || !Number.isInteger(fps) || fps < 1 || fps > 60) {
  throw new RangeError('Expected 1–720 frames and 1–60 fps');
}
const height = width * 5 / 8;
if (width < 160 || width > 1920 || !Number.isInteger(height)) throw new RangeError('Invalid frame width');
const bytes = new Uint8ClampedArray(width * height * 4);
const render = createHeart(width, height, bytes);
for (let i = 0; i < count; i++) {
  render(i / fps);
  if (!process.stdout.write(Buffer.from(bytes))) await once(process.stdout, 'drain');
}
