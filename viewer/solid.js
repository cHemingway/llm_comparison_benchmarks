// An interactive view of a STEP file, in 3D and without perspective, with the size of the box around it.
"use strict";

class Solid {
  static VERTEX = `#version 300 es
    in vec3 at, normal, color;
    uniform mat3 turn;
    uniform vec3 middle;
    uniform vec4 view;  // scale in x and y, then the shift
    uniform float depth;
    out vec3 facing, shade;
    void main() {
      vec3 p = turn * (at - middle);
      facing = turn * normal;
      shade = pow(color, vec3(1.0 / 2.2));  // STEP readers give linear colours
      gl_Position = vec4(p.xy * view.xy + view.zw, -p.z / depth, 1.0);
    }`;
  static FRAGMENT = `#version 300 es
    precision highp float;
    in vec3 facing, shade;
    out vec4 result;
    void main() {
      vec3 n = normalize(facing);
      if (n.z < 0.0) n = -n;
      result = vec4(shade * (0.35 + 0.65 * max(dot(n, normalize(vec3(-0.35, 0.5, 0.8))), 0.0)), 1.0);
    }`;

  // bytes: an ArrayBuffer, which the worker takes over
  static read(bytes) {
    return new Promise((done, fail) => {
      const worker = new Worker("step-worker.js");
      const end = (action, value) => { worker.terminate(); action(value); };
      worker.onmessage = ({ data }) => (data.error ? end(fail, new Error(`the STEP file can't be read (${data.error})`)) : end(done, data.meshes));
      worker.onerror = (event) => end(fail, new Error(`the STEP reader didn't start (${event.message || "not loaded"})`));
      worker.postMessage(bytes, [bytes]);
    });
  }

  constructor(meshes) {
    this.low = [Infinity, Infinity, Infinity];
    this.high = [-Infinity, -Infinity, -Infinity];
    const corners = [];
    for (const mesh of meshes) this.add(mesh, corners);
    this.vertices = new Float32Array(corners);
    this.size = this.high.map((v, i) => v - this.low[i]);
    this.middle = this.high.map((v, i) => (v + this.low[i]) / 2);
    this.radius = Math.hypot(...this.size) / 2;

    const [x, y, z] = this.size;
    this.canvas = document.createElement("canvas");
    this.canvas.setAttribute("aria-label", "3D view. Drag to turn, scroll or pinch to zoom, right-drag or two fingers to move.");
    this.canvas.tabIndex = 0;
    const text = document.createElement("p");
    text.className = "box";
    text.textContent = `Box around it: ${x.toFixed(1)} \u00d7 ${y.toFixed(1)} \u00d7 ${z.toFixed(1)} mm, ${(x * y * z / 1000).toFixed(1)} cm\u00b3`;
    this.bar = document.createElement("div");
    this.bar.className = "bar";
    for (const [label, yaw, pitch] of [["Corner", -30, 35], ["Top", 0, 90], ["Bottom", 0, -90], ["Front", 0, 0], ["Side", 90, 0]]) {
      const button = document.createElement("button");
      button.textContent = label;
      button.addEventListener("click", () => this.look(yaw, pitch));
      this.bar.append(button);
    }
    this.bar.append(text);
    this.host = document.createElement("div");
    this.host.className = "board solid";
    this.host.append(this.bar, this.canvas);
    this.start();
    this.listen();
    this.look(-30, 35);
    new ResizeObserver(() => this.draw()).observe(this.canvas);
  }

  // One corner after another, as position, normal and colour: faces of one solid can have colours of their own.
  add({ positions, normals, index, color, faces }, corners) {
    const colors = new Array(index.length / 3).fill(color || [0.49, 0.52, 0.55]);
    for (const face of faces || []) if (face.color) colors.fill(face.color, face.first, face.last + 1);
    for (let i = 0; i < index.length; i++) {
      const at = index[i] * 3;
      for (let k = 0; k < 3; k++) {
        this.low[k] = Math.min(this.low[k], positions[at + k]);
        this.high[k] = Math.max(this.high[k], positions[at + k]);
      }
      corners.push(positions[at], positions[at + 1], positions[at + 2]);
      corners.push(...(normals ? normals.subarray(at, at + 3) : [0, 0, 1]), ...colors[Math.floor(i / 3)]);
    }
  }

  start() {
    const gl = this.gl = this.canvas.getContext("webgl2", { antialias: true });
    if (!gl) throw new Error("This browser can't show 3D. The STEP file is under Files.");
    const program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, Solid.VERTEX], [gl.FRAGMENT_SHADER, Solid.FRAGMENT]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(`The 3D view didn't start: ${gl.getProgramInfoLog(program)}`);
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, this.vertices, gl.STATIC_DRAW);
    ["at", "normal", "color"].forEach((name, i) => {
      const place = gl.getAttribLocation(program, name);
      gl.enableVertexAttribArray(place);
      gl.vertexAttribPointer(place, 3, gl.FLOAT, false, 36, i * 12);
    });
    this.uniform = Object.fromEntries(["turn", "middle", "view", "depth"].map((n) => [n, gl.getUniformLocation(program, n)]));
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0.082, 0.098, 0.114, 1);
  }

  look(yaw, pitch) {
    Object.assign(this, { yaw, pitch, zoom: 1, shift: [0, 0] });
    this.draw();
  }

  // Rows: right, up and towards the viewer. At a pitch of 90 degrees it is seen from above.
  turn() {
    const [y, p] = [this.yaw * Math.PI / 180, this.pitch * Math.PI / 180], [c, s, cp, sp] = [Math.cos(y), Math.sin(y), Math.cos(p), Math.sin(p)];
    return [[c, s, 0], [-s * sp, c * sp, cp], [s * cp, -c * cp, sp]];
  }

  draw() {
    cancelAnimationFrame(this.waiting);
    this.waiting = requestAnimationFrame(() => {
      const { gl, canvas } = this, ratio = window.devicePixelRatio || 1;
      const [width, height] = [canvas.clientWidth, canvas.clientHeight];
      if (!width || !height) return;
      if (canvas.width !== Math.round(width * ratio) || canvas.height !== Math.round(height * ratio)) {
        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);
      }
      const rows = this.turn();
      const across = (row) => row.reduce((sum, v, i) => sum + Math.abs(v) * this.size[i], 0);  // what the box takes up on screen
      this.scale = 0.9 * Math.min(width / across(rows[0]), height / across(rows[1])) * this.zoom;  // pixels per mm
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.uniformMatrix3fv(this.uniform.turn, true, rows.flat());
      gl.uniform3fv(this.uniform.middle, this.middle);
      gl.uniform4f(this.uniform.view, 2 * this.scale / width, 2 * this.scale / height, 2 * this.shift[0] / width, -2 * this.shift[1] / height);
      gl.uniform1f(this.uniform.depth, this.radius * 1.01);
      gl.drawArrays(gl.TRIANGLES, 0, this.vertices.length / 9);
    });
  }

  // x, y: the point on the screen that stays where it is, from the canvas's middle
  enlarge(factor, x, y) {
    const zoom = Math.min(40, Math.max(0.5, this.zoom * factor)), real = zoom / this.zoom;
    this.shift = [x + (this.shift[0] - x) * real, y + (this.shift[1] - y) * real];
    this.zoom = zoom;
  }

  listen() {
    const { canvas } = this, fingers = new Map();
    const from = (e) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2]; };
    const middle = () => { const all = [...fingers.values()]; return [0, 1].map((k) => all.reduce((sum, f) => sum + f[k], 0) / all.length); };
    const spread = () => { const [a, b] = [...fingers.values()]; return b ? Math.hypot(a[0] - b[0], a[1] - b[1]) : 0; };
    canvas.addEventListener("pointerdown", (e) => { canvas.setPointerCapture(e.pointerId); fingers.set(e.pointerId, from(e)); });
    for (const name of ["pointerup", "pointercancel"]) canvas.addEventListener(name, (e) => fingers.delete(e.pointerId));
    canvas.addEventListener("pointermove", (e) => {
      if (!fingers.has(e.pointerId)) return;
      const [before, wide] = [middle(), spread()];
      fingers.set(e.pointerId, from(e));
      const after = middle(), dx = after[0] - before[0], dy = after[1] - before[1];
      if (fingers.size > 1 || e.buttons & 2 || e.shiftKey) {
        this.shift = [this.shift[0] + dx, this.shift[1] + dy];
        if (wide) this.enlarge(spread() / wide, ...after);
      } else {
        this.yaw -= dx * 0.5;
        this.pitch = Math.min(90, Math.max(-90, this.pitch + dy * 0.5));
      }
      this.draw();
    });
    canvas.addEventListener("contextmenu", (e) => e.preventDefault());
    canvas.addEventListener("wheel", (e) => { e.preventDefault(); this.enlarge(Math.exp(-e.deltaY * 0.0015), ...from(e)); this.draw(); }, { passive: false });
    canvas.addEventListener("keydown", (e) => {
      const step = { ArrowLeft: [10, 0], ArrowRight: [-10, 0], ArrowUp: [0, 10], ArrowDown: [0, -10] }[e.key];
      if (step) { this.yaw += step[0]; this.pitch = Math.min(90, Math.max(-90, this.pitch + step[1])); }
      else if (e.key === "+" || e.key === "=") this.enlarge(1.2, 0, 0);
      else if (e.key === "-") this.enlarge(1 / 1.2, 0, 0);
      else return;
      e.preventDefault();
      this.draw();
    });
  }
}
