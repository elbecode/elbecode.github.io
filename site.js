(function () {
  var pages = {
    index: { theme: '', logo: 'elbe-code-logo.svg' },
    requirements: { theme: 'theme-purple', logo: 'elbe-code-logo-purple.svg' },
    library: { theme: 'theme-green', logo: 'elbe-code-logo-green.svg' },
    opensource: { theme: 'theme-orange', logo: 'elbe-code-logo-orange.svg' },
    homelab: { theme: 'theme-red', logo: 'elbe-code-logo-red.svg' }
  };

  var nav = [
    { key: 'focus', label: 'Focus Areas', href: 'index.html#focus', anchor: '#focus' },
    { key: 'about', label: 'About', href: 'index.html#about', anchor: '#about' },
    { key: 'requirements', label: 'Requirements', href: 'requirements-engineering.html' },
    { key: 'library', label: 'Library Development', href: 'library-development.html' },
    { key: 'opensource', label: 'Open Source', href: 'open-source.html' },
    { key: 'homelab', label: 'Homelab', href: 'homelab.html' }
  ];

  var current = document.documentElement.getAttribute('data-page') || 'index';
  var page = pages[current] || pages.index;

  if (page.theme) {
    document.documentElement.classList.add(page.theme);
  }

  function render() {
    var header = document.getElementById('site-header');
    if (header) {
      var links = nav.map(function (item) {
        var href = current === 'index' && item.anchor ? item.anchor : item.href;
        var active = item.key === current ? ' aria-current="page"' : '';
        return '<a href="' + href + '"' + active + '>' + item.label + '</a>';
      }).join('\n        ');

      header.innerHTML =
        '<div class="container topbar">\n' +
        '      <a class="brand" href="index.html">\n' +
        '        <img class="brand-logo" src="' + page.logo + '" alt="" aria-hidden="true">\n' +
        '        <span>Elbe Code</span>\n' +
        '      </a>\n' +
        '      <nav aria-label="Main navigation">\n        ' + links + '\n      </nav>\n' +
        '    </div>';
    }

    var footer = document.getElementById('site-footer');
    if (footer) {
      footer.innerHTML =
        '<div class="container">\n' +
        '      \u00a9 ' + new Date().getFullYear() +
        ' Elbe Code \u00b7 Personal site on software engineering and architecture\n' +
        '    </div>';
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', render);
  } else {
    render();
  }
})();
