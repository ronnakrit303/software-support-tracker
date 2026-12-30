const home = document.querySelector('.home');
const control = home.querySelector('.preview-motion');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
let visible = false;
let paused = false;
let started = false;

function updateMotion() {
  const allowed = !reducedMotion.matches;
  const running = allowed && !paused && visible && !document.hidden;
  control.hidden = !allowed;
  home.classList.toggle('motion-enabled', allowed);
  home.classList.toggle('motion-running', running);
  if (running && !started) {
    started = true;
    import('./aurora.js').then(({ mountAurora }) => mountAurora(home)).catch(() => {
      // CSS waves and the deadline graph still work if the optional effect cannot load.
    });
  }
}

control.addEventListener('click', () => {
  paused = !paused;
  control.textContent = paused ? control.dataset.play : control.dataset.pause;
  updateMotion();
});

const visibility = new IntersectionObserver(([entry]) => {
  visible = entry.isIntersecting;
  updateMotion();
});
visibility.observe(home);
document.addEventListener('visibilitychange', updateMotion);
reducedMotion.addEventListener('change', updateMotion);
updateMotion();
