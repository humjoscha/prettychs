// Mobile nav toggle + sticky shadow + small a11y niceties
(function () {
  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('site-nav');

  // Sticky shadow on scroll
  const onScroll = () => {
    if (!header) return;
    if (window.scrollY > 4) header.classList.add('is-scrolled');
    else header.classList.remove('is-scrolled');
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile nav open/close
  const setOpen = (open) => {
    if (!toggle || !nav) return;
    toggle.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('is-open', open);
  };
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') === 'true';
      setOpen(!open);
    });
    // Close on link click (mobile)
    nav.addEventListener('click', (e) => {
      if (e.target.closest('a')) setOpen(false);
    });
    // Close on Esc
    window.addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
  }

  // Smooth-scroll internal anchors
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const id = a.getAttribute('href').slice(1);
    if (!id) return;
    const el = document.getElementById(id);
    if (!el) return;
    e.preventDefault();
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  // Current year
  const y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();

// Simple share (uses Web Share API where available)
(function(){
  var btn = document.querySelector('[data-share]');
  if(!btn) return;
  btn.addEventListener('click', function(){
    var data = { title: document.title, url: location.href };
    if (navigator.share) {
      navigator.share(data).catch(function(){});
    } else {
      // Fallback: copy link
      window.prompt('Copy this link:', data.url);
    }
  });
})();
