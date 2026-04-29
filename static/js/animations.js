'use strict';

document.addEventListener('DOMContentLoaded', () => {

  /* ══════════════════════════════════════════════
     PARTICLE CANVAS
     ══════════════════════════════════════════════ */
  const canvas = document.getElementById('hero-canvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    let W, H, particles;
    const NUM = 80;
    const LINK_DIST = 120;

    function resize() {
      W = canvas.width  = window.innerWidth;
      H = canvas.height = window.innerHeight;
    }

    function initParticles() {
      particles = Array.from({ length: NUM }, () => ({
        x:  Math.random() * W,
        y:  Math.random() * H,
        vx: (Math.random() - 0.5) * 1.6,
        vy: (Math.random() - 0.5) * 1.6,
        r:  Math.random() * 2 + 1,
      }));
    }

    function draw() {
      ctx.clearRect(0, 0, W, H);

      // move & bounce
      particles.forEach(p => {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > W) p.vx *= -1;
        if (p.y < 0 || p.y > H) p.vy *= -1;

        // draw dot
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(0,188,212,0.6)';
        ctx.fill();
      });

      // draw connections
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x;
          const dy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < LINK_DIST) {
            const opacity = (1 - dist / LINK_DIST) * 0.4;
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = `rgba(0,188,212,${opacity})`;
            ctx.lineWidth = 0.8;
            ctx.stroke();
          }
        }
      }
      requestAnimationFrame(draw);
    }

    resize();
    initParticles();
    draw();
    window.addEventListener('resize', () => { resize(); initParticles(); }, { passive: true });
  }


  /* ══════════════════════════════════════════════
     COUNT-UP NUMBERS
     ══════════════════════════════════════════════ */
  const countEls = document.querySelectorAll('.count-up');
  if (countEls.length) {
    const ease = t => 1 - Math.pow(1 - t, 3);

    const countIO = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        countIO.unobserve(entry.target);
        const el     = entry.target;
        const target = parseInt(el.dataset.target, 10) || 0;
        const suffix = el.dataset.suffix || '';
        const dur    = 1500;
        const start  = performance.now();

        function tick(now) {
          const t = Math.min((now - start) / dur, 1);
          el.textContent = Math.round(ease(t) * target) + suffix;
          if (t < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      });
    }, { threshold: 0.5 });

    countEls.forEach(el => countIO.observe(el));
  }


  /* ══════════════════════════════════════════════
     SVG PROGRESS CIRCLES
     ══════════════════════════════════════════════ */
  const circles = document.querySelectorAll('.progress-ring-fill');
  if (circles.length) {
    const circleIO = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        circleIO.unobserve(entry.target);
        const el      = entry.target;
        const percent = parseFloat(el.dataset.percent) || 0;
        const r       = parseFloat(el.getAttribute('r')) || 50;
        const circ    = 2 * Math.PI * r;
        el.style.strokeDasharray  = circ;
        el.style.strokeDashoffset = circ;  // start hidden
        // animate after short delay
        setTimeout(() => {
          el.style.strokeDashoffset = circ * (1 - percent / 100);
        }, 150);
      });
    }, { threshold: 0.3 });

    circles.forEach(el => circleIO.observe(el));
  }


  /* ══════════════════════════════════════════════
     SMOOTH SCROLL (anchor links on this page)
     ══════════════════════════════════════════════ */
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });


  /* ══════════════════════════════════════════════
     NAVBAR SCROLL
     ══════════════════════════════════════════════ */
  const navbar = document.querySelector('.navbar-landing');
  if (navbar) {
    const onScroll = () => navbar.classList.toggle('scrolled', window.scrollY > 50);
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

});
