(() => {
  const doc = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const hasIO = 'IntersectionObserver' in window;

  // Language switch: remember the choice, keep the section the reader is on.
  const select = document.querySelector('#language');
  if (select) select.addEventListener('change', () => {
    try { localStorage.setItem('machi-site-language', select.value); } catch (_) {}
    const path = location.pathname.replace(/index\.html$/, '');
    const base = path.replace(/(?:ja|zh-Hans|zh-Hant-TW|zh-Hant-HK|en)\/$/, '');
    location.assign(base + select.value + '/' + location.hash);
  });

  // Header hairline once the page has scrolled.
  const bar = document.querySelector('.bar');
  let ticking = false;
  const parallax = [...document.querySelectorAll('[data-depth]')];
  const hero = document.querySelector('.hero');
  const onScroll = () => {
    ticking = false;
    const y = scrollY;
    bar.classList.toggle('scrolled', y > 4);
    if (reduce.matches || !hero) return;
    const limit = hero.offsetHeight;
    if (y > limit) return;
    for (const el of parallax) el.style.transform = `translate3d(0,${(y * el.dataset.depth).toFixed(1)}px,0)`;
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  // Reveals: elements rise in once as they enter the viewport.
  const reveals = [...document.querySelectorAll('.reveal')];
  if (!hasIO || reduce.matches) reveals.forEach(el => el.classList.add('in'));
  else {
    const io = new IntersectionObserver(entries => entries.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    reveals.forEach(el => io.observe(el));
  }

  // Feature tour: the step in the middle of the viewport picks the screen on the sticky phone.
  const steps = [...document.querySelectorAll('.tour-step')];
  const shots = [...document.querySelectorAll('.stage-phone img')];
  const dots = [...document.querySelectorAll('.tour-dots i')];
  const show = index => {
    steps.forEach((s, i) => s.classList.toggle('is-active', i === index));
    shots.forEach((img, i) => { img.classList.toggle('on', i === index); if (i === index) img.removeAttribute('aria-hidden'); else img.setAttribute('aria-hidden', 'true'); });
    dots.forEach((d, i) => d.classList.toggle('on', i === index));
  };
  if (steps.length) {
    show(0);
    if (hasIO) {
      const tour = new IntersectionObserver(entries => entries.forEach(e => {
        if (e.isIntersecting) show(steps.indexOf(e.target));
      }), { rootMargin: '-45% 0px -45% 0px' });
      steps.forEach(s => tour.observe(s));
    }
    // Warm the other screens once the page has settled, so a switch never waits on the network.
    addEventListener('load', () => setTimeout(() => shots.forEach(img => { img.loading = 'eager'; }), 600));
  }

  // Year in review: pages advance like the app's replay, only while on screen.
  const story = document.querySelector('.story');
  const button = document.querySelector('.playback');
  if (story && button) {
    const pages = [...story.querySelectorAll('.r-page')];
    const segs = [...story.querySelectorAll('.segments i')];
    let index = 0, paused = reduce.matches, visible = false, inView = false;
    const label = button.querySelector('.pb-label');
    const render = () => {
      pages.forEach((p, i) => p.classList.toggle('on', i === index));
      segs.forEach((s, i) => {
        s.classList.toggle('done', i < index);
        s.classList.remove('run');
        if (i === index) { void s.offsetWidth; s.classList.add('run'); }
      });
    };
    const go = next => { index = (next + pages.length) % pages.length; render(); };
    const sync = () => {
      story.classList.toggle('paused', paused);
      story.classList.toggle('idle', !visible);
      button.setAttribute('aria-pressed', String(paused));
      label.textContent = paused ? button.dataset.play : button.dataset.pause;
    };
    segs.forEach((s, i) => s.addEventListener('animationend', () => { if (i === index && !paused && visible) go(index + 1); }));
    button.addEventListener('click', () => { paused = !paused; sync(); });
    story.addEventListener('click', e => {
      const r = story.getBoundingClientRect();
      go(index + (e.clientX - r.left < r.width * 0.3 ? -1 : 1));
    });
    const update = () => { visible = inView && !document.hidden; sync(); };
    if (hasIO) new IntersectionObserver(([e]) => { inView = e.isIntersecting; update(); }, { threshold: 0.4 }).observe(story);
    else inView = true;
    document.addEventListener('visibilitychange', update);
    if (reduce.matches) index = 1;
    render(); update();
  }
})();
