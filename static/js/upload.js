'use strict';

document.addEventListener('DOMContentLoaded', () => {

  /* ══════════════════════════════════════════════
     UPLOAD ZONE
     ══════════════════════════════════════════════ */
  const dropZone   = document.getElementById('drop-zone');
  const fileInput  = document.getElementById('file-input');
  const previewImg = document.getElementById('preview-img');
  const dropText   = document.getElementById('drop-text');
  const fileNameEl = document.getElementById('file-name');
  const fileSizeEl = document.getElementById('file-size');
  const removeBtn  = document.getElementById('remove-btn');
  const errorEl    = document.getElementById('upload-error');
  const submitBtn  = document.getElementById('submit-btn');
  const uploadForm = document.getElementById('upload-form');
  const overlay    = document.getElementById('loading-overlay');
  const statusEl   = document.getElementById('loading-status');

  if (!dropZone) return;   // not on upload page

  function formatBytes(b) {
    if (b < 1024)       return b + ' B';
    if (b < 1024 * 1024) return (b / 1024).toFixed(1) + ' KB';
    return (b / (1024 * 1024)).toFixed(1) + ' MB';
  }

  function showError(msg) {
    if (errorEl) { errorEl.textContent = msg; errorEl.style.display = 'block'; }
  }
  function clearError() {
    if (errorEl) { errorEl.textContent = ''; errorEl.style.display = 'none'; }
  }
  function enableSubmit()  { if (submitBtn) submitBtn.disabled = false; }
  function disableSubmit() { if (submitBtn) submitBtn.disabled = true; }

  function showPreview(file) {
    const reader = new FileReader();
    reader.onload = e => {
      if (previewImg) { previewImg.src = e.target.result; previewImg.style.display = 'block'; }
      if (dropText)   dropText.style.display = 'none';
      if (removeBtn)  removeBtn.style.display = 'block';
      if (fileNameEl) fileNameEl.textContent = file.name;
      if (fileSizeEl) fileSizeEl.textContent = formatBytes(file.size);
      dropZone.classList.add('has-file');
    };
    reader.readAsDataURL(file);
  }

  function clearFile() {
    if (fileInput)  fileInput.value = '';
    if (previewImg) { previewImg.src = ''; previewImg.style.display = 'none'; }
    if (dropText)   dropText.style.display = '';
    if (removeBtn)  removeBtn.style.display = 'none';
    if (fileNameEl) fileNameEl.textContent = '';
    if (fileSizeEl) fileSizeEl.textContent = '';
    dropZone.classList.remove('has-file', 'dragover');
    disableSubmit();
    clearError();
  }

  function handleFile(file) {
    if (!file) return;
    const allowed = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!allowed.includes(file.type)) {
      showError('Please upload a JPG or PNG image.');
      return;
    }
    if (file.size > 16 * 1024 * 1024) {
      showError('File too large. Maximum 16 MB allowed.');
      return;
    }
    clearError();
    showPreview(file);
    enableSubmit();
  }

  // Drag events
  dropZone.addEventListener('dragover', e => {
    e.preventDefault();
    dropZone.classList.add('dragover');
  });
  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
  dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (fileInput && file) {
      const dt = new DataTransfer();
      dt.items.add(file);
      fileInput.files = dt.files;
    }
    handleFile(file);
  });

  // Click to browse
  dropZone.addEventListener('click', e => {
    if (e.target === removeBtn || (removeBtn && removeBtn.contains(e.target))) return;
    if (fileInput) fileInput.click();
  });

  if (fileInput) {
    fileInput.addEventListener('change', e => handleFile(e.target.files[0]));
  }
  if (removeBtn) {
    removeBtn.addEventListener('click', e => { e.stopPropagation(); clearFile(); });
  }


  /* ══════════════════════════════════════════════
     MODE CARDS
     ══════════════════════════════════════════════ */
  const modeCards = document.querySelectorAll('.mode-card');
  modeCards.forEach(card => {
    card.addEventListener('click', () => {
      modeCards.forEach(c => c.classList.remove('selected'));
      card.classList.add('selected');
      const radio = card.querySelector('input[type=radio]');
      if (radio) radio.checked = true;
    });
  });


  /* ══════════════════════════════════════════════
     LOADING OVERLAY ON SUBMIT
     ══════════════════════════════════════════════ */
  if (uploadForm && overlay) {
    const msgs = [
      'Preprocessing image…',
      'Running AI model…',
      'Extracting features…',
      'Generating results…',
    ];
    let msgIdx = 0;

    uploadForm.addEventListener('submit', e => {
      if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
        e.preventDefault();
        showError('Please select a file before submitting.');
        return;
      }
      overlay.classList.add('active');
      if (statusEl) statusEl.textContent = msgs[0];
      const iv = setInterval(() => {
        msgIdx = (msgIdx + 1) % msgs.length;
        if (statusEl) statusEl.textContent = msgs[msgIdx];
      }, 1500);
      // clear on navigation (safety)
      window.addEventListener('pagehide', () => clearInterval(iv));
    });
  }


  /* ══════════════════════════════════════════════
     CONFIDENCE BARS (result page)
     ══════════════════════════════════════════════ */
  document.querySelectorAll('.confidence-fill[data-width]').forEach(bar => {
    const target = parseFloat(bar.dataset.width) || 0;
    setTimeout(() => { bar.style.width = target + '%'; }, 150);
  });


  /* ══════════════════════════════════════════════
     RESULT RING (result page)
     ══════════════════════════════════════════════ */
  const ringFill = document.querySelector('.progress-ring-fill[data-percent]');
  if (ringFill) {
    const r     = parseFloat(ringFill.getAttribute('r')) || 55;
    const circ  = 2 * Math.PI * r;
    const pct   = parseFloat(ringFill.dataset.percent) || 0;
    ringFill.style.strokeDasharray  = circ;
    ringFill.style.strokeDashoffset = circ;
    setTimeout(() => {
      ringFill.style.strokeDashoffset = circ * (1 - pct / 100);
    }, 200);
  }


  /* ══════════════════════════════════════════════
     COPY LINK (result page)
     ══════════════════════════════════════════════ */
  const copyBtn = document.getElementById('copy-link-btn');
  if (copyBtn) {
    copyBtn.addEventListener('click', () => {
      navigator.clipboard.writeText(window.location.href).then(() => {
        const orig = copyBtn.textContent;
        copyBtn.textContent = 'Copied!';
        setTimeout(() => { copyBtn.textContent = orig; }, 2000);
      });
    });
  }


  /* ══════════════════════════════════════════════
     PASSWORD STRENGTH (register page)
     ══════════════════════════════════════════════ */
  const pwInput  = document.getElementById('password');
  const strengthFill  = document.getElementById('strength-fill');
  const strengthLabel = document.getElementById('strength-label');

  if (pwInput && strengthFill) {
    pwInput.addEventListener('input', () => {
      const v = pwInput.value;
      let score = 0;
      if (v.length >= 8)  score++;
      if (v.length >= 12) score++;
      if (/\d/.test(v))   score++;
      if (/[a-zA-Z]/.test(v)) score++;

      const levels = [
        { pct: 0,   color: '',                    text: '' },
        { pct: 25,  color: 'var(--color-danger)', text: 'Too short' },
        { pct: 50,  color: 'var(--color-warning)', text: 'Fair' },
        { pct: 75,  color: 'var(--color-warning)', text: 'Good' },
        { pct: 100, color: 'var(--color-success)', text: 'Strong' },
      ];
      const l = levels[Math.min(score, 4)];
      strengthFill.style.width      = l.pct + '%';
      strengthFill.style.background = l.color;
      if (strengthLabel) strengthLabel.textContent = l.text;
    });
  }


  /* ══════════════════════════════════════════════
     CONFIRM PASSWORD (register page)
     ══════════════════════════════════════════════ */
  const confirmInput  = document.getElementById('confirm_password');
  const matchIndicator = document.getElementById('match-indicator');

  if (confirmInput && pwInput && matchIndicator) {
    function checkMatch() {
      if (!confirmInput.value) { matchIndicator.textContent = ''; return; }
      const match = confirmInput.value === pwInput.value;
      matchIndicator.textContent = match ? '✓ Passwords match' : '✗ Passwords do not match';
      matchIndicator.style.color = match
        ? 'var(--color-success)'
        : 'var(--color-danger)';
    }
    confirmInput.addEventListener('input', checkMatch);
    pwInput.addEventListener('input', checkMatch);
  }


  /* ══════════════════════════════════════════════
     REGISTER SUBMIT GUARD
     ══════════════════════════════════════════════ */
  const registerForm = document.getElementById('register-form');
  if (registerForm) {
    registerForm.addEventListener('submit', e => {
      const user  = document.getElementById('username');
      const email = document.getElementById('email');
      const pw    = document.getElementById('password');
      const terms = document.getElementById('terms');

      let ok = true;
      [user, email, pw, terms].forEach(el => {
        if (!el) return;
        if (el.type === 'checkbox' && !el.checked) ok = false;
        else if (el.type !== 'checkbox' && !el.value.trim()) ok = false;
      });
      if (pw && pw.value.length < 8) ok = false;

      if (!ok) {
        e.preventDefault();
        showError('Please complete all required fields.');
      }
    });
  }


  /* ══════════════════════════════════════════════
     PASSWORD SHOW / HIDE TOGGLE
     ══════════════════════════════════════════════ */
  document.querySelectorAll('.pw-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = document.getElementById(btn.dataset.target);
      if (!target) return;
      const isText = target.type === 'text';
      target.type = isText ? 'password' : 'text';
      btn.innerHTML = isText ? eyeIcon() : eyeOffIcon();
    });
  });

  function eyeIcon() {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>`;
  }
  function eyeOffIcon() {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>`;
  }


  /* ══════════════════════════════════════════════
     HISTORY FILTER PILLS
     ══════════════════════════════════════════════ */
  const pills = document.querySelectorAll('.pill[data-filter]');
  const tableRows = document.querySelectorAll('tr[data-has-tumor]');

  if (pills.length && tableRows.length) {
    pills.forEach(pill => {
      pill.addEventListener('click', () => {
        pills.forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        const filter = pill.dataset.filter;
        const weekAgo = Date.now() - 7 * 24 * 3600 * 1000;

        tableRows.forEach(row => {
          const hasTumor = row.dataset.hasTumor === 'true';
          const dateStr  = row.dataset.date || '';
          let show = true;

          if (filter === 'tumor')    show = hasTumor;
          else if (filter === 'no-tumor') show = !hasTumor;
          else if (filter === 'week') {
            const d = dateStr ? new Date(dateStr).getTime() : 0;
            show = d >= weekAgo;
          }
          row.style.display = show ? '' : 'none';
        });
      });
    });
  }


  /* ══════════════════════════════════════════════
     DELETE CONFIRMATION (history)
     ══════════════════════════════════════════════ */
  document.querySelectorAll('.delete-form').forEach(form => {
    form.addEventListener('submit', e => {
      if (!confirm('Delete this analysis? This cannot be undone.')) {
        e.preventDefault();
      }
    });
  });

  /* ── Clear history confirmation ── */
  const clearForm = document.getElementById('clear-history-form');
  if (clearForm) {
    clearForm.addEventListener('submit', e => {
      if (!confirm('Clear all history? This cannot be undone.')) {
        e.preventDefault();
      }
    });
  }

});
