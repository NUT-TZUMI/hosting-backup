// Original procedural media for the Mukdahan clinic. No DOM, network or dependencies.
// The camera faces a pair of swept 3D glass ribbons above a rippling river.
// Render into an RGBA8 array, where time and time since last interaction are seconds.
export function createHeart(width, height, pixels) {
  if (!Number.isInteger(width) || width < 160 || width > 1920 || height !== width * 5 / 8 ||
      !(pixels instanceof Uint8ClampedArray) || pixels.length !== 4 * width * height) {
    throw new RangeError('Expected a 16:10 RGBA8 buffer, width 160–1920');
  }
  const W = width, H = height, K = W / 960, C = pixels;
  const zBuffer = new Float32Array(W * H);
  const { sin, cos, exp, abs, min, max, sqrt, floor, ceil, PI } = Math, TAU = PI * 2;
  const sq = x => x * x, bell = (x, w) => exp(-sq(x / w)), frac = x => x - floor(x);
  const sky = new Uint8ClampedArray(C.length);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4;
    const deep = max(0, 1 - .65 * sq((x / K - 480) / 480) - .58 * sq((y / K - 280) / 310));
    sky[i] = 3 + 4 * deep;
    sky[i + 1] = 11 + 19 * deep;
    sky[i + 2] = 37 + 41 * deep;
    sky[i + 3] = 255;
  }
  let seed = 1843;
  const rand = () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 4294967296);
  const stars = Array.from({ length: 500 }, () => [rand(), rand(), rand(), rand()]);

  // Additive splats with a soft quartic falloff.
  function light(x, y, rx, ry, r, g, b, sharp = false) {
    x *= K; y *= K; rx *= K; ry *= K;
    const u = 1 / (rx * rx), v = 1 / (ry * ry);
    for (let j = max(0, ceil(y - ry)), end = min(H - 1, floor(y + ry)); j <= end; j++) {
      const a = 1 - sq(y - j) * v, dx = sqrt(max(0, a)) * rx;
      for (let k = max(0, ceil(x - dx)), m = min(W - 1, floor(x + dx)), i = (j * W + k) * 4; k <= m; k++, i += 4) {
        let f = a - sq(x - k) * u;
        f *= f;
        if (sharp) f *= f;
        C[i] += r * f; C[i + 1] += g * f; C[i + 2] += b * f;
      }
    }
  }
  function sparkle(x, y, s, r, g, b) {
    light(x, y, 26 * s, 26 * s, r * .4, g * .4, b * .4, true);
    light(x, y, 38 * s, 1.25 * s, r * .52, g * .52, b * .52);
    light(x, y, 1.2 * s, 16 * s, r * .55, g * .55, b * .55);
    light(x, y, 7 * s, 7 * s, r, g, b, true);
    light(x, y, 3 * s, 3 * s, 250, 250, 255);
  }
  function line(x, y, X, Y, r, g, b) {
    x *= K; y *= K; X *= K; Y *= K;
    const dx = X - x, dy = Y - y, h = abs(dx) > abs(dy);
    const steps = max(1, ceil(max(abs(dx), abs(dy)))), strength = min(1, sqrt(dx * dx + dy * dy) / steps);
    const sx = dx / steps, sy = dy / steps;
    for (let j = 0; j < steps; j++, x += sx, y += sy) {
      if (x < 1 || x >= W - 2 || y < 1 || y >= H - 2) continue;
      const px = h ? floor(x + .5) : floor(x), py = h ? floor(y) : floor(y + .5);
      let i = 4 * (W * py + px), alpha = h ? y - py : x - px, a = strength * (1 - alpha);
      C[i] += r * a; C[i + 1] += g * a; C[i + 2] += b * a;
      i += h ? 4 * W : 4;
      a = alpha * strength;
      C[i] += r * a; C[i + 1] += g * a; C[i + 2] += b * a;
    }
  }

  // Gouraud shading of projected triangles. Vertex layout is x, y, depth, R, G, B.
  function triangle(A, B, D) {
    const ax = A[0], ay = A[1], bx = B[0], by = B[1], cx = D[0], cy = D[1];
    const x1 = bx - ax, x2 = cx - ax, y1 = by - ay, y2 = cy - ay;
    const det = x1 * y2 - x2 * y1;
    if (abs(det) < .00005) return;
    const ix = y2 / det, iy = -x2 / det, jx = -y1 / det, jy = x1 / det;
    const left = max(0, ceil(min(ax, bx, cx))), right = min(W - 1, floor(max(ax, bx, cx)));
    for (let y = max(0, ceil(min(ay, by, cy))), last = min(H - 1, floor(max(ay, by, cy))); y <= last; y++) {
      let i = y * W + left, u = ix * (left - ax) + iy * (y - ay), v = jx * (left - ax) + jy * (y - ay);
      for (let x = left; x <= right; x++, i++, u += ix, v += jx) {
        if (u < -.00001 || v < -.00001 || u + v > 1.00001) continue;
        const a = 1 - u - v, z = a * A[2] + u * B[2] + v * D[2];
        if (z < zBuffer[i]) continue;
        zBuffer[i] = z;
        const k = i * 4;
        C[k] = a * A[3] + u * B[3] + v * D[3];
        C[k + 1] = a * A[4] + u * B[4] + v * D[4];
        C[k + 2] = a * A[5] + u * B[5] + v * D[5];
      }
    }
  }
  const bez = (a, b, c, d, t) => a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t ** 3;
  function path(s, t) {
    const q = t * 2, p = q - 1;
    return [s * (q < 1 ? bez(0, 122, 273, 173, q) : bez(173, 119, 43, 0, p)),
      q < 1 ? bez(-78, -253, -82, 29, q) : bez(29, 89, 134, 201, p),
      s * 47 * sin(TAU * t) + 19 * sin(2 * TAU * t)];
  }
  // Orthogonal frame along the two Bézier spines for a varying elliptical cross section.
  const N = W < 640 ? 106 : 156, M = W < 640 ? 36 : 52;
  const halves = [-1, 1].map(s => Array.from({ length: N + 1 }, (_, i) => {
    const t = i / N, p = path(s, t), lo = path(s, t - .0001), hi = path(s, t + .0001);
    const dx = hi[0] - lo[0], dy = hi[1] - lo[1], dz = hi[2] - lo[2];
    const d = Math.hypot(dx, dy), l = Math.hypot(dx, dy, dz);
    return { p, n: [-s * dy / d, s * dx / d, 0], bin: [-dx * dz / d / l, -dy * dz / d / l, d / l], t };
  }));
  const bands = Array.from({ length: M + 1 }, (_, i) => [cos(i * TAU / M), sin(i * TAU / M)]);
  const mesh = Array.from({ length: (N + 1) * (M + 1) }, () => new Float32Array(6));
  return function render(seconds, yaw = 0, pitch = 0, hit = 10) {
    C.set(sky); zBuffer.fill(-1e4);
    const t = seconds, phase = t * TAU / 12, beat = frac(t / 1.5);
    const pulse = bell(beat - .25, .058) + .45 * bell(beat - .40, .073);
    const kick = min(1, hit * 9) * exp(-hit * 2.8);
    const scale = 1 + .027 * pulse + .012 * sin(phase * 3) + .047 * kick;
    const turn = .24 * sin(phase) + yaw, tilt = .075 * cos(phase * 2 + .8) + pitch;
    const ca = cos(turn), sa = sin(turn), cb = cos(tilt), sb = sin(tilt);
    const lift = 251 + 6 * sin(phase * 2 + .4);
    function project(x, y, z) {
      const xx = ca * x + sa * z, zz = ca * z - sa * x;
      const yy = cb * y - sb * zz, depth = sb * y + cb * zz, f = scale * 1060 / (1060 - depth);
      return [480 + xx * f, lift + yy * f, depth];
    }
    light(305, 219, 355, 288, 2, 27, 71);
    light(655, 215, 332, 281, 47, 1, 30);
    light(480, 462, 510, 93, 14, 27, 52);
    for (const [x, y, z, j] of stars) {
      const X = 960 * x + 28 * (z - .5) * sin(phase) + yaw * z * 75, Y = 430 * y + 21 * cos(phase + j * TAU) + pitch * z * 60;
      const l = (.32 + .3 * sin(j * 30 + phase * 4) + .3 * z) * (.17 + .75 * z * z);
      if (z > .982) light(X, Y, 8, 8, l * 40, l * 53, l * 82, true);
      light(X, Y, .95 + 1.48 * z, .95 + 1.48 * z, 119 * l, 154 * l, 210 * l);
    }
    // Receding water surface and dispersive tap ripples.
    const tip = project(0, 201, 0), water = 481;
    for (let j = 0; j < 52; j++) {
      const v = j / 51, depthFactor = .36 + v * v * 1.8;
      const row = water + 52 * (depthFactor - 1);
      let px, py;
      for (let i = 0; i <= 126; i++) {
        const X = i * 7.8 - 11, dx = (X - 480) / depthFactor, d = Math.hypot(dx, 180 * (depthFactor - 1));
        const wave = 2.2 * sin(.022 * dx + phase * 3 + j * .33) + 1.12 * sin(.049 * dx - phase * 4 + j * .5);
        const ripple = bell(d - 170 * hit, 75) * max(0, 1 - hit * .4);
        const Y = row + depthFactor * (wave + 1.9 * cos(.064 * d - phase * 5) * bell(d, 255))
          + 9 * depthFactor * sin(d * .07 - hit * 9) * ripple;
        const a = (.5 + .5 * cos(phase * 3 + i * .17 - j * .07)) * .55 + .1;
        const spec = bell(dx, 30 + 60 * v) * (.5 + .5 * sin(j * 27 + phase * 4)) ** 3;
        const k = bell(X - 480, 445) * (a * (.12 + .54 * v) + spec * (.8 + pulse * .5) + ripple);
        const red = bell(X - 634, 118);
        if (i > 0) line(px, py, X, Y, (22 + 115 * red) * k + spec * 65, (98 - 40 * red) * k + spec * 97, 195 * k + spec * 129);
        if (j > 7 && sin(i * 84.2 + j * 75.9) > .944) light(X, Y, 1 + v * 2.4, .8 + v * 1.1, k * 98, k * 158, k * 208);
        px = X; py = Y;
      }
    }
    for (let j = 0; j < 3; j++) {
      const f = frac(t / 3 + j / 3), r = 22 + 225 * f, brightness = (1 - f) ** 2;
      let px, py;
      for (let k = 0; k <= 220; k++) {
        const a = k / 220 * TAU, X = 480 + r * cos(a), Y = water + r * .145 * sin(a) + .8 * cos(12 * a + phase * 4);
        if (k) line(px, py, X, Y, brightness * 84, brightness * 151, brightness * 234);
        px = X; py = Y;
      }
    }
    light(480, water, 158, 24, 48, 94, 140, true);
    light(480, water, 88, 4, 132, 180, 210);
    light(480, water - 5, 13, 53, 44, 78, 115, true);
    // Interlaced streams from either bank. A foreground strand crosses the glass.
    function streams(front) {
      for (const s of [-1, 1]) {
        for (let h = 0; h < (front ? 5 : 14); h++) {
          let px, py;
          const v = h / (front ? 5 : 14), a = phase * 2 + v * 2.2 + s;
          for (let i = 0; i <= 150; i++) {
            const u = i / 150, e = sin(PI * u);
            const X = 480 + s * (1 - u) * 520, Y = 287 + u * 142 + 49 * cos(7 * u + a) * e
              + 46 * (v - .5) * cos(9 * u + a) + s * 50 * (1 - u) - 75 * e * cos(4 * u + s);
            const l = e * (.2 + .8 * sq(cos(phase * 3 - 6 * u + v))) * (front ? .49 : .25);
            if (i) line(px, py, X, Y, l * (s < 0 ? 40 : 225), l * (s < 0 ? 138 : 54), l * (s < 0 ? 245 : 109));
            if (h === 1 && i % 4 === 0) light(X, Y, 3, 3, 230 * l, 199 * l, 250 * l);
            px = X; py = Y;
          }
        }
      }
    }
    streams(false);
    for (const s of [-1, 1]) {
      const spine = halves[s < 0 ? 0 : 1], blue = s < 0;
      for (let i = 0; i <= N; i++) {
        const { p, n, bin, t: u } = spine[i];
        const [X, Y] = project(...p);
        if (i % 8 === 0) light(X, Y, 77, 77, blue ? 0 : 46, blue ? 19 : 2, blue ? 49 : 9, true);
        const z = 6.6 * u + .43 * sin(phase * 2 + u * 5) + s * .48;
        const taper = sin(u * PI) ** .68 * (1.35 - .75 * u);
        const major = .7 + 50 * taper, minor = .6 + 19 * taper;
        const spin = s * z, cs = cos(spin), sn = sin(spin);
        const flow = .5 + .5 * cos(phase * 4 - u * 12 + s);
        for (let j = 0; j <= M; j++) {
          const [c, d] = bands[j];
          const a = c * major * cs - d * minor * sn, b = c * major * sn + d * minor * cs;
          const point = project(p[0] + n[0] * a + bin[0] * b, p[1] + n[1] * a + bin[1] * b, p[2] + bin[2] * b);
          const norm = 1 / sqrt(sq(c * minor) + sq(d * major));
          const xn = (c * minor * cs - d * major * sn) * norm, yn = (c * minor * sn + d * major * cs) * norm;
          const nx = n[0] * xn + bin[0] * yn, ny = n[1] * xn + bin[1] * yn, nz = bin[2] * yn;
          const facing = abs(cb * (ca * nz - sa * nx) + sb * ny);
          const edge = (1 - min(1, facing)) ** 3;
          const streak = sin(3.7 * u + .45 * sin(phase * 2) + j * TAU / M * 2);
          const facets = bell(streak, .15) * (.37 + .63 * flow);
          const shine = bell(.51 * nx - .74 * ny + .45 * nz - .68, .085);
          const thin = bell(c + .28 * sin(10 * u - phase * 2), .073);
          const white = .77 * shine + .55 * facets + .53 * edge + .36 * thin;
          const tint = .24 + .28 * flow + .42 * abs(c) + .2 * cos(11 * u + 3 * c) + .5 * kick;
          const v = mesh[i * (M + 1) + j];
          v[0] = point[0] * K; v[1] = point[1] * K; v[2] = point[2];
          v[3] = (blue ? 3 + 13 * tint : 14 + 236 * tint) + white * 219;
          v[4] = (blue ? 9 + 129 * tint : 3 + 17 * tint) + white * (blue ? 235 : 188);
          v[5] = (blue ? 42 + 199 * tint : 24 + 61 * tint) + white * (blue ? 255 : 170);
        }
      }
      for (let i = 1; i <= N; i++) for (let j = 1; j <= M; j++) {
        const k = i * (M + 1) + j, a = k - M - 1;
        triangle(mesh[k], mesh[k - 1], mesh[a]);
        triangle(mesh[k - 1], mesh[a - 1], mesh[a]);
      }
      // Light fibres suspended in front of and behind the curves.
      for (let h = 0; h < 14; h++) {
        let px, py;
        for (let i = 0; i <= N; i++) {
          const { p, n, bin, t: u } = spine[i];
          const a = 7 * u + .53 * sin(phase * 2 + h * .1) + .17 * h + s;
          const thickness = (56 + 17 * cos(h * 13)) * sin(PI * u) ** .6;
          const n1 = cos(a) * thickness, n2 = sin(a) * thickness;
          const [x, y, z] = project(p[0] + n[0] * n1 + bin[0] * n2, p[1] + n[1] * n1 + bin[1] * n2, p[2] + bin[2] * n2);
          const hot = bell(u - frac(t / 3 + h / 7), .05);
          const l = (.1 + .18 * sin(h * 2) ** 4 + hot * .72) * sin(u * PI) ** .58;
          if (i && z >= zBuffer[Math.round(y * K) * W + Math.round(x * K)] - 2) {
            line(px, py, x, y, l * (blue ? 116 : 245), l * (blue ? 205 : 116), l * (blue ? 255 : 114));
            if (h % 4 === 0 && i === Math.round(frac(t / 3 + h / 7) * N)) {
              sparkle(x, y, .93 * sin(PI * u), 174, 194, 248);
            }
          }
          px = x; py = y;
        }
      }
    }
    streams(true);
    // Symbolic pulse of light across the opening. Not a measured ECG.
    const trace = [[-211,6],[-153,6],[-109,6],[-92,3],[-79,-10],[-64,5],[-47,6],[-35,18],
      [-12,-64],[10,54],[26,0],[41,6],[55,3],[76,-15],[89,-12],[110,5],[149,6],[211,6]];
    const lead = frac(t / 3 + .31);
    let prev, lit = false;
    for (let j = 1; j < trace.length; j++) {
      const [x0, y0] = trace[j - 1], [x1, y1] = trace[j];
      const len = ceil(Math.hypot(x1 - x0, y1 - y0));
      for (let i = 0; i < len; i++) {
        const a = i / len, x = x0 + (x1 - x0) * a, u = (x + 211) / 422;
        const [X, Y] = project(x, y0 + (y1 - y0) * a, 12 * cos(u * TAU));
        const glow = bell(lead - u, .09), f = max(0, min(1, (1 - abs(x) / 210) * 3.6)) * (.72 + glow + .4 * kick);
        if (prev) {
          line(prev[0], prev[1], X, Y, 193 * f, 230 * f, 254 * f);
          light(X, Y, 2.8, 2.8, 48 * f, 79 * f, 118 * f);
          if (i % 3 === 0) light(X, Y, 14, 14, 2 * f, 13 * f, 24 * f, true);
        }
        if (!lit && u >= lead) {
          sparkle(X, Y, 1.38 * min(1, sin(PI * u) * 3), 156, 219, 255);
          lit = true;
        }
        prev = [X, Y];
      }
    }
    sparkle(tip[0], tip[1], 1.14 + .35 * pulse + kick, 198, 208, 255);
    for (const [a, b, c, d] of stars) {
      const u = frac(c + t / 6), s = a > .5 ? 1 : -1;
      const p = path(s, u), theta = 17 * d + 3 * phase + u * TAU;
      const r = sin(u * PI) * (27 + 112 * b * b);
      const [x, y] = project(p[0] + cos(theta) * r, p[1] + sin(theta) * r, p[2] + r * (a - .5));
      const l = sq(sin(d * 153 + phase * 4)) * sin(PI * u) ** .5;
      if (b > .98) sparkle(x, y, .15 + l * .62, 216, 187, 122);
      else light(x, y, .95 + d * 1.9, .95 + d * 1.9, l * 224, l * 201, l * 147);
    }
  };
}
