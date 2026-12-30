const home = document.querySelector('.home');
const control = home.querySelector('.preview-motion');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const preferenceKey = 'sst-home-motion';
let visible = false;
let started = false;
let choice = null;

try {
  const saved = sessionStorage.getItem(preferenceKey);
  if (saved === 'play' || saved === 'pause') choice = saved;
} catch {
  // Playback still works for the current page when browser storage is unavailable.
}

function wantsPlayback() {
  return choice === null ? !reducedMotion.matches : choice === 'play';
}

function updateMotion() {
  const play = wantsPlayback();
  const running = play && visible && !document.hidden;
  const keepPausedFrame = choice === 'pause' && home.classList.contains('motion-enabled');
  control.textContent = play ? control.dataset.pause : control.dataset.play;
  control.hidden = false;
  home.classList.toggle('motion-enabled', play || keepPausedFrame);
  home.classList.toggle('motion-running', running);
  if (running && !started) {
    started = true;
    import('./aurora.js').then(({ mountAurora }) => mountAurora(home)).catch(() => {
      // CSS waves and the deadline graph still work if the optional effect cannot load.
    });
  }
}

control.addEventListener('click', () => {
  choice = wantsPlayback() ? 'pause' : 'play';
  try {
    sessionStorage.setItem(preferenceKey, choice);
  } catch {
    // The choice remains valid until this page is reloaded.
  }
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
