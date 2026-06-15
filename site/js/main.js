/* Автосалон «Центральный» — interactions & scroll animations */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- sticky header shrink ---- */
  var header = document.getElementById('header');
  function onScroll() {
    if (window.scrollY > 40) header.classList.add('scrolled');
    else header.classList.remove('scrolled');
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---- mobile burger (simple anchor scroll fallback) ---- */
  var burger = document.querySelector('.burger');
  if (burger) {
    burger.addEventListener('click', function () {
      document.getElementById('select').scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' });
    });
  }

  /* ---- count-up for trust numbers ---- */
  function countUp(el) {
    var target = parseFloat(el.getAttribute('data-count'));
    if (isNaN(target)) return;
    if (reduceMotion) { el.textContent = formatNum(target); return; }
    var dur = 1200, start = null, decimals = target % 1 !== 0 ? 1 : 0;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = formatNum(target * eased, decimals);
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  function formatNum(n, d) { return (d ? n.toFixed(d) : Math.round(n)).toString(); }

  /* ---- GSAP scroll reveals (guarded if CDN blocked) ---- */
  function initGsap() {
    if (typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') {
      // Fallback: just show everything
      document.querySelectorAll('.reveal').forEach(function (n) { n.style.opacity = 1; n.style.transform = 'none'; });
      runCounters();
      return;
    }
    gsap.registerPlugin(ScrollTrigger);

    if (!reduceMotion) {
      gsap.utils.toArray('.reveal').forEach(function (el) {
        gsap.fromTo(el, { opacity: 0, y: 40 }, {
          opacity: 1, y: 0, duration: 0.9, ease: 'power3.out',
          scrollTrigger: { trigger: el, start: 'top 85%' }
        });
      });
      // hero parallax on the 3D stage
      gsap.to('.hero-stage', {
        yPercent: 12, ease: 'none',
        scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true }
      });
    } else {
      document.querySelectorAll('.reveal').forEach(function (n) { n.style.opacity = 1; n.style.transform = 'none'; });
    }
    runCounters();
  }

  function runCounters() {
    var nums = document.querySelectorAll('.trust .num [data-count], .trust .num[data-count]');
    if (typeof ScrollTrigger !== 'undefined' && !reduceMotion) {
      ScrollTrigger.create({
        trigger: '.trust', start: 'top 90%', once: true,
        onEnter: function () { nums.forEach(countUp); }
      });
    } else {
      nums.forEach(countUp);
    }
  }

  if (document.readyState === 'complete') initGsap();
  else window.addEventListener('load', initGsap);
})();
