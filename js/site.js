// Beginner Cam website. The pages work without this file: it adds the hero
// viewfinder you can drag, the lines switches, tabs, looks and download bar.
(function () {
  'use strict';
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hero: move the photo until the face sits on the crossing.
  var finder = $('.finder');
  if (finder) {
    var glass = $('.finder__glass', finder), photo = $('.finder__photo', finder);
    var cue = $('.finder__cue span', finder), said = $('.finder__said', finder);
    var START = { x: -0.31, y: 0.2 };              // off target, in frame widths
    var MIN = { x: -0.33, y: -0.12 }, MAX = { x: 0.03, y: 0.3 }; // photo edges
    var pos = { x: 0, y: 0 }, drag = null, on = null;

    var words = function () {
      if (on) return 'Lined up';
      if (Math.abs(pos.x) > Math.abs(pos.y)) return pos.x < 0 ? 'Move the photo right' : 'Move the photo left';
      return pos.y > 0 ? 'Move the photo up' : 'Move the photo down';
    };
    var draw = function () {
      var w = glass.clientWidth, off = Math.hypot(pos.x, pos.y);
      photo.style.setProperty('--dx', pos.x * w + 'px');
      photo.style.setProperty('--dy', pos.y * w + 'px');
      photo.style.setProperty('--tilt', (still ? 0 : Math.min(off * 7, 2.4)) + 'deg');
      photo.style.setProperty('--zoom', 1 + Math.min(off * 0.2, 0.06));
      finder.style.setProperty('--rx', pos.x * w + 'px');
      finder.style.setProperty('--ry', pos.y * w + 'px');
      var now = off < 0.035;
      if (now !== on) {
        on = now;
        finder.classList.toggle('is-on', on);
        if (said) said.textContent = on ? 'Lined up' : '';
      }
      cue.textContent = words();
    };
    var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
    var move = function (x, y) { pos.x = clamp(x, MIN.x, MAX.x); pos.y = clamp(y, MIN.y, MAX.y); draw(); };
    var ease = function (x, y) {
      finder.classList.add('is-easing');
      move(x, y);
      setTimeout(function () { finder.classList.remove('is-easing'); }, 1200);
    };
    var touched = false;

    glass.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      touched = true;
      finder.classList.remove('is-easing');
      drag = { x: e.clientX, y: e.clientY, px: pos.x, py: pos.y };
      glass.setPointerCapture(e.pointerId);
    });
    glass.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var w = glass.clientWidth;
      var x = drag.px + (e.clientX - drag.x) / w;
      // A finger moving up or down scrolls the page, so on touch the height
      // follows the sideways move.
      var y = e.pointerType === 'touch'
        ? (drag.px ? drag.py * clamp(x / drag.px, 0, 1) : drag.py)
        : drag.py + (e.clientY - drag.y) / w;
      move(x, y);
    });
    ['pointerup', 'pointercancel'].forEach(function (t) {
      glass.addEventListener(t, function () {
        if (drag && Math.hypot(pos.x, pos.y) < 0.07) ease(0, 0); // close enough: settle
        drag = null;
      });
    });
    glass.addEventListener('keydown', function (e) {
      var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
      if (!d) return;
      e.preventDefault();
      touched = true;
      move(pos.x + d[0] * 0.03, pos.y + d[1] * 0.03);
    });
    glass.tabIndex = 0;
    $('.finder__again', finder).addEventListener('click', function () { touched = true; ease(START.x, START.y); });
    window.addEventListener('resize', draw);

    if (still) {
      move(0, 0);
    } else { // once, on load: the shot lines itself up
      move(START.x, START.y);
      setTimeout(function () { if (!touched) ease(0, 0); }, 1100);
    }
  }

  // Lines on or off
  $$('.shot .switch').forEach(function (b) {
    b.addEventListener('click', function () {
      var off = b.closest('.shot').classList.toggle('is-off');
      b.setAttribute('aria-pressed', String(!off));
    });
  });

  // Scene tabs
  $$('.tabs').forEach(function (list) {
    var tabs = $$('[role=tab]', list);
    var pick = function (tab, focus) {
      tabs.forEach(function (t) {
        var me = t === tab;
        t.setAttribute('aria-selected', String(me));
        t.tabIndex = me ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !me;
      });
      if (focus) tab.focus();
      var r = tab.offsetLeft - (list.clientWidth - tab.offsetWidth) / 2;
      list.scrollTo({ left: r, behavior: still ? 'auto' : 'smooth' });
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { pick(t); });
      t.addEventListener('keydown', function (e) {
        var to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
        if (to === undefined) return;
        e.preventDefault();
        pick(tabs[(to + tabs.length) % tabs.length], true);
      });
    });
    pick(tabs[0]);
  });

  // Looks
  var look = $('.looks__photo img');
  $$('.looks__list button').forEach(function (b) {
    var load = function () { new Image().src = b.dataset.src; };
    b.addEventListener('pointerenter', load, { once: true });
    b.addEventListener('focus', load, { once: true });
    b.addEventListener('click', function () {
      $$('.looks__list button').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      look.src = b.dataset.src;
      look.alt = b.dataset.alt;
    });
  });

  // Phones: send "Get the app" and the bar to their own store.
  var ua = navigator.userAgent;
  var mine = /Android/i.test(ua) ? 'google'
    : /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'apple' : null;
  var own = mine && $('.store[data-store="' + mine + '"]');
  if (own) {
    document.documentElement.classList.add('on-phone');
    $$('[data-get]').forEach(function (a) { a.href = own.href; });
    $$('.stores .store').forEach(function (a) { if (a.dataset.store !== mine) a.remove(); });
  }

  // Download bar: in when the store buttons near the top are out of sight.
  var bar = $('.bar'), stores = $('.stores');
  if (bar && stores && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      var e = es[es.length - 1];
      bar.classList.toggle('is-in', !e.isIntersecting && e.boundingClientRect.top < 0);
    }).observe(stores);
  }
  var print = $('[data-print]');
  if (print) print.addEventListener('click', function () { window.print(); });
})();
