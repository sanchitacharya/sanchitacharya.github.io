(function () {
  const body = document.body;
  const toggle = document.querySelector('.menu-toggle');
  const backdrop = document.querySelector('.sidebar-backdrop');
  if (!toggle) return;

  function close() {
    body.classList.remove('nav-open');
  }

  function open() {
    body.classList.add('nav-open');
  }

  toggle.addEventListener('click', function () {
    if (body.classList.contains('nav-open')) close();
    else open();
  });

  if (backdrop) backdrop.addEventListener('click', close);

  document.querySelectorAll('.sidebar__nav a').forEach(function (link) {
    link.addEventListener('click', close);
  });
})();
