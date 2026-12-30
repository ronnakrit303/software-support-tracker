const vertexShader = `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = vec4(position.xy, 0.0, 1.0);
  }
`;

const fragmentShader = `
  varying vec2 vUv;
  uniform float uTime;
  uniform vec2 uPointer;

  void main() {
    vec2 p = vUv + vec2(uPointer.x, -uPointer.y) * 0.055;
    float wave = 0.24 + 0.16 * sin(p.x * 5.6 - uTime * 0.62)
      + 0.09 * sin(p.x * 10.5 + uTime * 0.84);
    float distanceToWave = abs(p.y - wave);
    float veil = exp(-distanceToWave * 13.0);
    float thread = exp(-abs(p.y - wave - 0.07 * sin(p.x * 12.0 - uTime)) * 41.0);
    float fold = 0.5 + 0.5 * sin(p.x * 8.0 - uTime * 0.5);
    vec3 color = mix(vec3(0.22, 0.44, 0.74), vec3(0.27, 0.79, 0.65), fold);
    float fade = smoothstep(0.06, 0.55, p.x) * (1.0 - smoothstep(0.8, 1.0, p.y));
    gl_FragColor = vec4(color, (veil * 0.34 + thread * 0.16) * fade);
  }
`;

export async function mountShader(home, art, pointer) {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('webgl2', {
    alpha: true, depth: false, stencil: false, antialias: false, powerPreference: 'low-power',
  });
  if (!context) return;

  const { Mesh, OrthographicCamera, PlaneGeometry, Scene, ShaderMaterial, WebGLRenderer } =
    await import('./vendor/three-0.188.0.js');

  const renderer = new WebGLRenderer({ canvas, context, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.25));
  const scene = new Scene();
  const camera = new OrthographicCamera(-1, 1, 1, -1, 0, 2);
  camera.position.z = 1;
  const uniforms = { uTime: { value: 0 }, uPointer: { value: [0, 0] } };
  const geometry = new PlaneGeometry(2, 2);
  const material = new ShaderMaterial({
    uniforms, vertexShader, fragmentShader, transparent: true, depthTest: false, depthWrite: false,
  });
  scene.add(new Mesh(geometry, material));
  canvas.className = 'aurora-shader';
  art.prepend(canvas);

  let frame = 0;
  let lastFrame = 0;
  const running = () => home.classList.contains('motion-running');
  function render(now) {
    frame = requestAnimationFrame(render);
    const elapsed = now - lastFrame;
    if (elapsed < 30) return;
    uniforms.uTime.value += Math.min(elapsed, 70) / 1000;
    uniforms.uPointer.value[0] = pointer.x;
    uniforms.uPointer.value[1] = pointer.y;
    renderer.render(scene, camera);
    lastFrame = now;
  }

  function update() {
    canvas.hidden = !home.classList.contains('motion-enabled');
    if (running() && !frame) {
      lastFrame = performance.now();
      frame = requestAnimationFrame(render);
    } else if (!running() && frame) {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  }

  const resize = new ResizeObserver(() => {
    renderer.setSize(art.clientWidth, art.clientHeight, false);
    renderer.render(scene, camera);
  });
  resize.observe(art);
  const motion = new MutationObserver(update);
  motion.observe(home, { attributes: true, attributeFilter: ['class'] });
  canvas.addEventListener('webglcontextlost', () => {
    cancelAnimationFrame(frame);
    motion.disconnect();
    resize.disconnect();
    geometry.dispose();
    material.dispose();
    renderer.dispose();
    canvas.remove();
  }, { once: true });
  update();
}
