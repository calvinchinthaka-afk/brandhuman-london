// Brand Human: mobile menu and enquiry form
(function () {
  var header = document.querySelector('.site-header');
  var btn = document.querySelector('.menu-btn');
  function setMenu(open) {
    header.classList.toggle('open', open);
    btn.setAttribute('aria-expanded', String(open));
    btn.textContent = open ? 'Close' : 'Menu';
    document.body.style.overflow = open ? 'hidden' : '';
  }
  btn.addEventListener('click', function () { setMenu(!header.classList.contains('open')); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && header.classList.contains('open')) { setMenu(false); btn.focus(); }
  });
  window.matchMedia('(min-width: 961px)').addEventListener('change', function (e) { if (e.matches) setMenu(false); });

  // Service index: show the picture for the service being pointed at
  document.querySelectorAll('.index').forEach(function (index) {
    var looks = index.querySelectorAll('.look > div');
    index.querySelectorAll('.rows a').forEach(function (link, i) {
      function show() { looks.forEach(function (l, n) { l.classList.toggle('on', n === i); }); }
      link.addEventListener('pointerenter', show);
      link.addEventListener('focus', show);
    });
  });

  var form = document.getElementById('enquiry');
  if (!form) return;
  var status = form.querySelector('.status');
  var EMAIL = 'hello@brandhuman.london';

  // Pre-select a service from a link such as /contact?service=Corporate%20video
  var wanted = new URLSearchParams(location.search).get('service');
  if (wanted) Array.prototype.forEach.call(form.elements.service.options, function (o) { if (o.text === wanted) o.selected = true; });

  function brief() {
    var rows = [['Name', 'name'], ['Company', 'company'], ['Email', 'email'], ['What I need', 'service'], ['Date', 'date'], ['Budget', 'budget']];
    return rows.map(function (r) { var v = form.elements[r[1]].value.trim(); return v ? r[0] + ': ' + v : ''; })
      .filter(Boolean).join('\n') + '\n\n' + form.elements.message.value.trim();
  }
  function valid() {
    var first = null;
    Array.prototype.forEach.call(form.querySelectorAll('[required]'), function (f) {
      var bad = !f.checkValidity();
      f.setAttribute('aria-invalid', String(bad));
      if (bad) f.setAttribute('aria-describedby', 'form-status'); else f.removeAttribute('aria-describedby');
      if (bad && !first) first = f;
    });
    if (first) {
      status.textContent = first.type === 'email' && first.value ? 'That email address doesn’t look right.' : 'Please add your name, email and a few words about the project.';
      first.focus();
    }
    return !first;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (form.elements._gotcha.value || !valid()) return;
    var endpoint = form.dataset.endpoint;
    if (!endpoint) {
      var subject = 'Project enquiry: ' + form.elements.service.value;
      location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(brief());
      status.textContent = 'Your email app should now be open with the brief filled in. Press send there to reach us. Nothing opened? Copy the brief and email it to ' + EMAIL + '.';
      return;
    }
    var send = form.querySelector('[type="submit"]');
    send.disabled = true;
    status.textContent = 'Sending…';
    fetch(endpoint, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
      .then(function (r) { if (!r.ok) throw new Error(); form.reset(); status.textContent = 'Thanks. Your brief is with us, and we’ll reply within one working day.'; })
      .catch(function () { status.textContent = 'That didn’t send. Please copy the brief and email it to ' + EMAIL + '.'; })
      .finally(function () { send.disabled = false; });
  });

  document.getElementById('copy').addEventListener('click', function () {
    if (!valid()) return;
    navigator.clipboard.writeText(brief()).then(
      function () { status.textContent = 'Brief copied. Paste it into an email to ' + EMAIL + '.'; },
      function () { status.textContent = 'Your browser blocked copying. Please email ' + EMAIL + ' directly.'; }
    );
  });
})();
