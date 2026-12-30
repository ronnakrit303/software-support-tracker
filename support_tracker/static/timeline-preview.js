const home = document.querySelector('.home');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
let visible = false;
let started = false;

function updateMotion() {
  const allowed = !reducedMotion.matches;
  const running = allowed && visible && !document.hidden;
  home.classList.toggle('motion-enabled', allowed);
  home.classList.toggle('motion-running', running);
  if (running && !started) {
    started = true;
    import('./aurora.js').then(({ mountAurora }) => mountAurora(home)).catch(() => {
      // CSS waves and the deadline graph still work if the optional effect cannot load.
    });
  }
}

const visibility = new IntersectionObserver(([entry]) => {
  visible = entry.isIntersecting;
  updateMotion();
});
visibility.observe(home);
document.addEventListener('visibilitychange', updateMotion);
reducedMotion.addEventListener('change', updateMotion);
updateMotion();
