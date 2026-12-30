import { gsap } from './vendor/gsap-3.15.1.js';
import { mountShader } from './aurora-shader.js';

export function mountAurora(home) {
  const art = home.querySelector('.aurora-art');
  const pointer = { x: 0, y: 0 };
  const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
  const shiftX = gsap.quickTo(art, 'x', { duration: 0.62, ease: 'power3.out' });
  const shiftY = gsap.quickTo(art, 'y', { duration: 0.62, ease: 'power3.out' });
  const pointerX = gsap.quickTo(pointer, 'x', { duration: 0.65, ease: 'power3.out' });
  const pointerY = gsap.quickTo(pointer, 'y', { duration: 0.65, ease: 'power3.out' });
  const running = () => home.classList.contains('motion-running');
  const intro = running() ? gsap.from(home.querySelectorAll('.hero-copy > *'), {
    y: 12, opacity: 0.78, duration: 0.65, stagger: 0.07, ease: 'power3.out',
    clearProps: 'transform,opacity',
  }) : null;

  function shift(x, y) {
    shiftX(x * 18);
    shiftY(y * 12);
    pointerX(x);
    pointerY(y);
  }

  home.addEventListener('pointermove', event => {
    if (event.pointerType !== 'mouse' || !finePointer.matches || !running()) return;
    const bounds = home.getBoundingClientRect();
    shift((event.clientX - bounds.left) / bounds.width * 2 - 1,
      (event.clientY - bounds.top) / bounds.height * 2 - 1);
  }, { passive: true });
  home.addEventListener('pointerleave', () => { if (running()) shift(0, 0); });

  const observer = new MutationObserver(() => {
    if (!running()) {
      intro?.progress(1);
      [shiftX, shiftY, pointerX, pointerY].forEach(mover => mover.tween.pause());
    }
    if (!home.classList.contains('motion-enabled')) {
      gsap.set(art, { x: 0, y: 0 });
      pointer.x = pointer.y = 0;
    }
  });
  observer.observe(home, { attributes: true, attributeFilter: ['class'] });
  mountShader(home, art, pointer).catch(() => {
    // Browsers without WebGL keep the SVG and CSS mesh.
  });
}
