// An interactive view of a STEP file, in 3D and without perspective, with the size of the box around it.
// It can have a PCB in it, drawn from its Gerbers.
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
    uniform float solidity;  // 1 can't be seen through
    out vec4 result;
    void main() {
      vec3 n = normalize(facing);
      if (n.z < 0.0) n = -n;
      result = vec4(shade * (0.35 + 0.65 * max(dot(n, normalize(vec3(-0.35, 0.5, 0.8))), 0.0)), solidity);
    }`;
  // A side of a PCB: a picture, which is clear where there are holes.
  static FACE_VERTEX = `#version 300 es
    in vec3 at;
    in vec2 place;
    uniform mat3 turn;
    uniform vec3 middle;
    uniform vec4 view;
    uniform float depth;
    out vec2 spot;
    out float light;
    void main() {
      vec3 p = turn * (at - middle), n = turn * vec3(0.0, 0.0, 1.0);
      spot = place;
      light = 0.35 + 0.65 * max(dot(n.z < 0.0 ? -n : n, normalize(vec3(-0.35, 0.5, 0.8))), 0.0);
      gl_Position = vec4(p.xy * view.xy + view.zw, -p.z / depth, 1.0);
    }`;
  static FACE_FRAGMENT = `#version 300 es
    precision highp float;
    in vec2 spot;
    in float light;
    uniform sampler2D picture;
    out vec4 result;
    void main() {
      vec4 color = texture(picture, spot);
      if (color.a < 0.5) discard;
      result = vec4(color.rgb / color.a * light, 1.0);
    }`;
  static LAMINATE = [0.36, 0.33, 0.14];
  static CLEAR = 0.22;  // how solid a see-through case is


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

  // pcb: what Gerber3D.read() gives, with at: where its Gerbers' origin is in the STEP file, as {x, y, z, thickness}. z is its underside.
  constructor(meshes, pcb) {
    this.low = [Infinity, Infinity, Infinity];
    this.high = [-Infinity, -Infinity, -Infinity];
    const corners = [];
    this.parts = meshes.map((mesh, i) => {
      const first = corners.length / 9;
      this.add(mesh, corners);
      return { name: mesh.name?.replaceAll("_", " ") || `Part ${i + 1}`, first, count: corners.length / 9 - first, shown: true };
    });
    this.vertices = new Float32Array(corners);
    this.size = this.high.map((v, i) => v - this.low[i]);
    this.middle = this.high.map((v, i) => (v + this.low[i]) / 2);
    this.radius = Math.hypot(...this.size) / 2;
    this.solidity = 1;
    if (pcb) this.addBoard(pcb);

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
    this.host.append(this.bar, ...(pcb ? [this.choices()] : []), this.canvas);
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

  // The PCB's edge goes with the other corners, and its two sides are pictures. The box around the STEP file stays as it is.
  addBoard({ box, loops, top, bottom, at }) {
    const corners = [], [low, high] = [at.z, at.z + at.thickness];
    for (const loop of loops) {
      for (let i = 0; i + 3 < loop.length; i += 2) {
        const [x1, y1, x2, y2] = [loop[i] + at.x, loop[i + 1] + at.y, loop[i + 2] + at.x, loop[i + 3] + at.y];
        const length = Math.hypot(x2 - x1, y2 - y1) || 1, rest = [(y2 - y1) / length, (x1 - x2) / length, 0, ...Solid.LAMINATE];
        for (const [x, y, z] of [[x1, y1, low], [x2, y2, low], [x2, y2, high], [x1, y1, low], [x2, y2, high], [x1, y1, high]]) corners.push(x, y, z, ...rest);
      }
    }
    const first = this.vertices.length / 9, all = new Float32Array(this.vertices.length + corners.length);
    all.set(this.vertices);
    all.set(corners, this.vertices.length);
    this.vertices = all;
    const [x0, y0, x1, y1] = [box[0] + at.x, box[1] + at.y, box[2] + at.x, box[3] + at.y];
    const face = (z, picture) => ({ picture, corners: new Float32Array([[x0, y0, 0, 1], [x1, y0, 1, 1], [x0, y1, 0, 0], [x1, y1, 1, 0]].flatMap(([x, y, u, v]) => [x, y, z, u, v])) });
    this.board = { first, count: corners.length / 9, shown: true, faces: [face(low, bottom), face(high, top)] };
    this.solidity = Solid.CLEAR;
  }

  // What to show, when there is a PCB inside
  choices() {
    const host = document.createElement("div");
    host.className = "layers";
    const choice = (name, on, change) => {
      const label = document.createElement("label"), box = Object.assign(document.createElement("input"), { type: "checkbox", checked: on });
      box.addEventListener("change", () => { change(box.checked); this.draw(); });
      label.append(box, name);
      host.append(label);
    };
    choice("PCB", true, (on) => { this.board.shown = on; });
    for (const part of this.parts) choice(part.name, true, (on) => { part.shown = on; });
    choice("See through the case", true, (on) => { this.solidity = on ? Solid.CLEAR : 1; });
    return host;
  }

  program(vertex, fragment) {
    const { gl } = this, program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(`The 3D view didn't start: ${gl.getProgramInfoLog(program)}`);
    return { program, uniform: Object.fromEntries(["turn", "middle", "view", "depth", "solidity"].map((n) => [n, gl.getUniformLocation(program, n)])) };
  }

  // A buffer of corners, with its own record of what is where in it. fields: [name, how many numbers]
  buffer({ program }, data, fields) {
    const { gl } = this, all = gl.createVertexArray(), width = fields.reduce((sum, [, n]) => sum + n, 0);
    gl.bindVertexArray(all);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    let from = 0;
    for (const [name, n] of fields) {
      const place = gl.getAttribLocation(program, name);
      gl.enableVertexAttribArray(place);
      gl.vertexAttribPointer(place, n, gl.FLOAT, false, width * 4, from * 4);
      from += n;
    }
    return all;
  }

  picture(canvas) {
    const { gl } = this, texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    for (const way of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, way, gl.CLAMP_TO_EDGE);
    const more = gl.getExtension("EXT_texture_filter_anisotropic");  // sharper when seen at an angle
    if (more) gl.texParameterf(gl.TEXTURE_2D, more.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    return texture;
  }

  start() {
    const gl = this.gl = this.canvas.getContext("webgl2", { antialias: true, alpha: false });
    if (!gl) throw new Error("This browser can't show 3D. The STEP file is under Files.");
    this.plain = this.program(Solid.VERTEX, Solid.FRAGMENT);
    this.corners = this.buffer(this.plain, this.vertices, [["at", 3], ["normal", 3], ["color", 3]]);
    if (this.board) {
      this.pictured = this.program(Solid.FACE_VERTEX, Solid.FACE_FRAGMENT);
      for (const face of this.board.faces) Object.assign(face, { all: this.buffer(this.pictured, face.corners, [["at", 3], ["place", 2]]), texture: this.picture(face.picture) });
    }
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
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
      const use = ({ program, uniform }) => {
        gl.useProgram(program);
        gl.uniformMatrix3fv(uniform.turn, true, rows.flat());
        gl.uniform3fv(uniform.middle, this.middle);
        gl.uniform4f(uniform.view, 2 * this.scale / width, 2 * this.scale / height, 2 * this.shift[0] / width, -2 * this.shift[1] / height);
        gl.uniform1f(uniform.depth, this.radius * 1.01);
      };
      if (this.board?.shown) {
        use(this.pictured);
        for (const { all, texture } of this.board.faces) {
          gl.bindVertexArray(all);
          gl.bindTexture(gl.TEXTURE_2D, texture);
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        }
      }
      use(this.plain);
      gl.bindVertexArray(this.corners);
      gl.uniform1f(this.plain.uniform.solidity, 1);
      if (this.board?.shown) gl.drawArrays(gl.TRIANGLES, this.board.first, this.board.count);
      // A see-through case goes last, and doesn't hide what is behind it.
      const clear = this.solidity < 1;
      if (clear) { gl.enable(gl.BLEND); gl.depthMask(false); gl.uniform1f(this.plain.uniform.solidity, this.solidity); }
      for (const part of this.parts) if (part.shown) gl.drawArrays(gl.TRIANGLES, part.first, part.count);
      if (clear) { gl.disable(gl.BLEND); gl.depthMask(true); }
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
