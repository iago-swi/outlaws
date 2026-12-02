// Blender trial 0.5.0: what moves in the air of a chapter. Fires burn (a flame of crossed sheets drawn by a shader, embers, smoke),
// lamps and fires flicker, chimneys smoke, and in dry country the wind drives dust along the ground.
// A level names its fires and its chimneys while it is built: world.fires = [[x, y, z, size, smokes]], world.smokes = [[x, y, z]].
import * as THREE from 'three';

const FLAME_VERT = /* glsl */ `
attribute float aSeed; varying vec2 vUv; varying float vSeed; uniform float uTime;
void main(){ vUv = uv; vSeed = aSeed; vec3 p = position;
  p.x += sin(uTime * 6.3 + aSeed * 9.0 + p.y * 3.0) * 0.07 * p.y;
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(p, 1.0); }`;
const FLAME_FRAG = /* glsl */ `
varying vec2 vUv; varying float vSeed; uniform float uTime;
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p){ return vn(p) * 0.6 + vn(p * 2.1 + 3.7) * 0.3 + vn(p * 4.3 + 9.1) * 0.1; }
void main(){
  float y = vUv.y, x = (vUv.x - 0.5) * 2.0;
  float n = fb(vec2(vUv.x * 2.6 + vSeed * 7.0, y * 2.0 - uTime * 2.3 + vSeed));
  float n2 = fb(vec2(vUv.x * 5.0 - vSeed * 3.0, y * 4.0 - uTime * 3.9));
  x += (n - 0.5) * 1.1 * y;
  float w = max(0.0, (1.0 - pow(y, 0.75)) * 0.8 * (0.65 + 0.7 * n2));
  float a = (1.0 - smoothstep(w * 0.3, w, abs(x))) * smoothstep(0.0, 0.07, y);
  float core = (1.0 - smoothstep(0.0, w * 0.55, abs(x))) * (1.0 - y);
  vec3 col = mix(vec3(3.2, 0.42, 0.03), vec3(5.0, 2.4, 0.45), core);
  col = mix(col, vec3(6.0, 5.2, 3.2), core * core * (1.0 - y));
  gl_FragColor = vec4(col * a, a);
}`;

export class Fx {
  constructor(game) { this.game = game; this.fires = []; this.smokes = []; this.lights = []; this.t = 0; this.gust = 0; this.mesh = null; }

  /** After a chapter is built. */
  setup(world, root, level) {
    this.fires = (world.fires || []).map((f, i) => ({ x: f[0], y: f[1], z: f[2], s: f[3] ?? 1, smoke: f[4] !== false, t: i * 0.07, ts: i * 0.3 }));
    this.smokes = (world.smokes || []).map((f, i) => ({ x: f[0], y: f[1], z: f[2], t: i * 0.21 }));
    this.gusts = level.gusts || 0; this.dust = level.dust || [0.6, 0.5, 0.4];
    this.lights = []; root.traverse((o) => { if (o.isPointLight) this.lights.push({ l: o, base: o.intensity, ph: this.lights.length * 2.7 }); });
    this.mesh = null;
    if (!this.fires.length) return;
    const pos = [], uv = [], idx = [];
    for (let k = 0; k < 3; k++) {                          // three upright sheets crossing in the middle
      const a = k * Math.PI / 3, c = Math.cos(a) * 0.5, s = Math.sin(a) * 0.5, b = k * 4;
      pos.push(-c, 0, -s, c, 0, s, c, 1, s, -c, 1, -s); uv.push(0, 0, 1, 0, 1, 1, 0, 1); idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
    g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(new Float32Array(this.fires.map((f, i) => (i * 0.618) % 1)), 1));
    const mat = new THREE.ShaderMaterial({ uniforms: { uTime: this.game.gfx.shared.uTime }, vertexShader: FLAME_VERT, fragmentShader: FLAME_FRAG, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
    const im = new THREE.InstancedMesh(g, mat, this.fires.length), m = new THREE.Matrix4();
    this.fires.forEach((f, i) => im.setMatrixAt(i, m.makeScale(0.95 * f.s, 1.35 * f.s, 0.95 * f.s).setPosition(f.x, f.y - 0.12 * f.s, f.z)));
    im.frustumCulled = false; im.renderOrder = 6; root.add(im); this.mesh = im;
  }

  update(dt, time) {
    const G = this.game, P = G.player.pos, Gl = G.gfx.glow, S = G.gfx.soft, r = Math.random;
    for (const q of this.lights) q.l.intensity = q.base * (0.87 + 0.08 * Math.sin(time * 11.3 + q.ph) + 0.05 * Math.sin(time * 27.1 + q.ph * 1.7));
    for (const f of this.fires) {
      if (Math.abs(f.x - P.x) + Math.abs(f.z - P.z) > 70) continue;
      f.t -= dt; f.ts -= dt;
      if (f.t <= 0) { f.t = 0.07 + r() * 0.1;               // an ember goes up
        Gl.spawn(f.x + (r() - 0.5) * 0.3 * f.s, f.y + 0.3 * f.s, f.z + (r() - 0.5) * 0.3 * f.s, (r() - 0.5) * 0.7, 1.1 + r() * 1.5, (r() - 0.5) * 0.7, { life: 0.8 + r() * 1.1, s0: 0.035, s1: 0.008, r: 4, g: 1.5, b: 0.3, a: 1, grav: -0.5, drag: 0.5 }); }
      if (f.smoke && f.ts <= 0) { f.ts = 0.22 + r() * 0.16;
        S.spawn(f.x, f.y + 1.0 * f.s, f.z, (r() - 0.5) * 0.25 + 0.2, 0.8 + r() * 0.4, (r() - 0.5) * 0.25, { life: 3 + r() * 2, s0: 0.3 * f.s, s1: 1.9 * f.s, r: 0.24, g: 0.23, b: 0.22, a: 0.3, grav: -0.2, drag: 0.3 }); }
    }
    for (const c of this.smokes) {
      c.t -= dt; if (c.t > 0) continue; c.t = 0.3 + r() * 0.25;
      if (Math.abs(c.x - P.x) + Math.abs(c.z - P.z) > 200) continue;
      S.spawn(c.x, c.y, c.z, (r() - 0.5) * 0.3 + 0.35, 0.7 + r() * 0.4, (r() - 0.5) * 0.3 + 0.1, { life: 4.5 + r() * 2.5, s0: 0.35, s1: 2.6, r: 0.62, g: 0.6, b: 0.58, a: 0.4, grav: -0.12, drag: 0.25 });
    }
    if (this.gusts) {                                       // dust the wind drives along the ground, where there is open sky
      this.gust -= dt;
      if (this.gust <= 0) { this.gust = 0.1 / this.gusts;
        const W = G.world, a = r() * 6.283, d = 6 + r() * 34, x = P.x + Math.cos(a) * d, z = P.z + Math.sin(a) * d, y = W.height(x, z), k = this.dust;
        if (y > (W.waterY ?? -1e9) && !W.inBox(x, z, y, 3)) S.spawn(x, y + 0.25, z, 2.2 + r() * 1.6, 0.1 + r() * 0.25, 0.5 + r() * 0.6, { life: 3 + r() * 2.5, s0: 0.5, s1: 2.6 + r() * 1.6, r: k[0], g: k[1], b: k[2], a: 0.11, grav: -0.03, drag: 0.1 }); }
    }
  }
}
