// Brand Human — site behaviour
(function () {
  const header = document.querySelector('.site-header');
  const onScroll = () => header && header.classList.toggle('scrolled', window.scrollY > 20);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Mobile menu
  const menuBtn = document.querySelector('.menu-btn');
  if (menuBtn) {
    menuBtn.addEventListener('click', () => {
      const open = document.body.classList.toggle('menu-open');
      menuBtn.setAttribute('aria-expanded', open);
    });
  }

  // Footer year
  document.querySelectorAll('[data-year]').forEach(el => (el.textContent = new Date().getFullYear()));

  // Reveal on scroll
  const reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(el => io.observe(el));
  } else {
    reveals.forEach(el => el.classList.add('in'));
  }

  // Work filters
  const filters = document.querySelectorAll('.filter');
  const cards = document.querySelectorAll('[data-cat]');
  filters.forEach(btn => {
    btn.addEventListener('click', () => {
      const cat = btn.dataset.filter;
      filters.forEach(b => b.setAttribute('aria-pressed', b === btn));
      cards.forEach(c => { c.hidden = cat !== 'all' && c.dataset.cat !== cat; });
    });
  });

  // Reel modal
  const modal = document.querySelector('.modal');
  if (modal) {
    const close = () => {
      modal.classList.remove('open');
      const v = modal.querySelector('video, iframe');
      if (v && v.tagName === 'VIDEO') v.pause();
    };
    document.querySelectorAll('[data-open-reel]').forEach(b => b.addEventListener('click', () => {
      modal.classList.add('open');
      modal.querySelector('.modal-close').focus();
    }));
    modal.querySelector('.modal-close').addEventListener('click', close);
    modal.addEventListener('click', e => { if (e.target === modal) close(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  }

  // Enquiry form — posts to the form's action (Formspree). Without JS it falls back to a normal POST.
  const form = document.querySelector('#enquiry');
  if (form) {
    const status = form.querySelector('.form-status');
    const button = form.querySelector('button[type="submit"]');
    const fallback = 'Something went wrong. Please email hello@brandhuman.london instead.';

    form.addEventListener('submit', async e => {
      e.preventDefault();
      status.textContent = '';
      if (form.querySelector('.hp input').value) return; // spam trap

      if (!form.checkValidity()) {
        const bad = form.querySelector(':invalid');
        status.textContent = bad.type === 'email' && bad.value
          ? 'Please enter a valid email address.'
          : 'Please fill in your name, email and a few words about the project.';
        bad.focus();
        return;
      }

      if (form.action.includes('YOUR_FORM_ID')) {
        status.textContent = 'This form isn’t connected yet. Please email hello@brandhuman.london.';
        return;
      }

      const label = button.textContent;
      button.disabled = true;
      button.textContent = 'Sending…';
      try {
        const res = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
        if (res.ok) {
          form.reset();
          status.textContent = 'Thanks — we’ll be in touch within one working day.';
        } else {
          const data = await res.json().catch(() => ({}));
          status.textContent = (data.errors && data.errors.map(x => x.message).join(' ')) || fallback;
        }
      } catch {
        status.textContent = fallback;
      } finally {
        button.disabled = false;
        button.textContent = label;
      }
    });
  }
})();
