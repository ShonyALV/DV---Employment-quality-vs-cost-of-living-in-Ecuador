// Light / dark theme. Loaded as a classic (blocking) script in <head>, so the theme is set before the
// page is painted and a saved dark theme never flashes light first.
//
// * Default: follow the operating system (prefers-color-scheme), and keep following it if it changes.
// * The button #theme-toggle overrides it; the choice is saved in localStorage ("theme": "light"|"dark").
// * The colours themselves live in css/style.css as custom properties under :root[data-theme="dark"],
//   so the charts change colour without being redrawn.
(function () {
  var KEY = 'theme';
  var media = window.matchMedia('(prefers-color-scheme: dark)');

  function saved() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }   // storage may be blocked
  }
  function current() {
    return document.documentElement.getAttribute('data-theme');
  }
  function apply(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    var button = document.getElementById('theme-toggle');
    if (button) {
      button.setAttribute('aria-pressed', String(theme === 'dark'));
      button.setAttribute('title', theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
    }
  }

  apply(saved() || (media.matches ? 'dark' : 'light'));

  // Follow the system only while the reader has not chosen a theme with the button.
  media.addEventListener('change', function (e) {
    if (!saved()) apply(e.matches ? 'dark' : 'light');
  });

  document.addEventListener('DOMContentLoaded', function () {
    var button = document.getElementById('theme-toggle');
    if (!button) return;
    apply(current());                                   // sync aria-pressed now that the button exists
    button.addEventListener('click', function () {
      var next = current() === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(KEY, next); } catch (e) { /* the theme still changes for this visit */ }
      apply(next);
    });
  });
})();
