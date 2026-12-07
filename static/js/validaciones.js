/**
 * Motor unificado de validaciones de formularios y ergonomía táctil
 * Sistema Web de Ventas y Pedidos - Parque Safari (Rancagua)
 */
(function () {
  'use strict';

  function getErrorElement(field) {
    const group = field.closest('.form-group') || field.parentElement;
    if (!group) return null;
    let err = group.querySelector('.field-error[data-for="' + (field.id || field.name) + '"]');
    if (!err) {
      err = group.querySelector('.field-error');
    }
    if (!err) {
      err = document.createElement('div');
      err.className = 'field-error';
      err.setAttribute('role', 'alert');
      err.setAttribute('data-for', field.id || field.name || '');
      field.insertAdjacentElement('afterend', err);
    }
    return err;
  }

  function setFieldState(field, valid, message) {
    const err = getErrorElement(field);
    if (valid) {
      field.classList.remove('is-invalid');
      if (field.value && field.value.trim() !== '') {
        field.classList.add('is-valid');
      } else {
        field.classList.remove('is-valid');
      }
      if (err) {
        err.textContent = '';
        err.classList.remove('visible');
      }
    } else {
      field.classList.remove('is-valid');
      field.classList.add('is-invalid');
      if (err) {
        err.textContent = '⚠️ ' + message;
        err.classList.add('visible');
      }
    }
  }

  function validateField(field) {
    if (field.disabled || field.type === 'hidden') return true;
    const raw = field.value || '';
    const val = field.type === 'password' ? raw : raw.trim();

    // Requerido
    if (field.required && val === '') {
      setFieldState(field, false, field.dataset.msgRequired || 'Este campo es obligatorio.');
      return false;
    }

    // Si está vacío y no es requerido, válido
    if (!field.required && val === '') {
      setFieldState(field, true, '');
      return true;
    }

    // Longitud mínima
    const minLen = field.getAttribute('minlength');
    if (minLen && val.length < parseInt(minLen, 10)) {
      setFieldState(
        field,
        false,
        field.dataset.msgMinlength || ('Debe ingresar al menos ' + minLen + ' caracteres.')
      );
      return false;
    }

    // Longitud máxima
    const maxLen = field.getAttribute('maxlength');
    if (maxLen && val.length > parseInt(maxLen, 10)) {
      setFieldState(
        field,
        false,
        field.dataset.msgMaxlength || ('No puede superar los ' + maxLen + ' caracteres.')
      );
      return false;
    }

    // Patrón Regex
    const pattern = field.getAttribute('pattern');
    if (pattern) {
      const regex = new RegExp('^' + pattern + '$');
      if (!regex.test(val)) {
        setFieldState(
          field,
          false,
          field.dataset.msgPattern || field.title || 'El formato ingresado no es válido.'
        );
        return false;
      }
    }

    // Validación numérica
    if (field.type === 'number') {
      const num = Number(val);
      if (Number.isNaN(num) || !Number.isFinite(num)) {
        setFieldState(field, false, 'Debe ingresar un valor numérico válido.');
        return false;
      }
      if (field.min !== '' && num < Number(field.min)) {
        setFieldState(
          field,
          false,
          field.dataset.msgMin || ('El valor mínimo permitido es ' + field.min + '.')
        );
        return false;
      }
      if (field.max !== '' && num > Number(field.max)) {
        setFieldState(
          field,
          false,
          field.dataset.msgMax || ('El valor máximo permitido es ' + field.max + '.')
        );
        return false;
      }
    }

    // Coincidencia de campos (ej: confirmar contraseña)
    if (field.dataset.match) {
      const target = document.getElementById(field.dataset.match);
      if (target && field.value !== target.value) {
        setFieldState(field, false, field.dataset.msgMatch || 'Los valores no coinciden.');
        return false;
      }
    }

    // Rango de fechas (fecha_fin >= fecha_inicio)
    if (field.dataset.dateAfter) {
      const startInput = document.getElementById(field.dataset.dateAfter);
      if (startInput && startInput.value && val && val < startInput.value) {
        setFieldState(field, false, 'La fecha final no puede ser anterior a la fecha inicial.');
        return false;
      }
    }

    setFieldState(field, true, '');
    return true;
  }

  function updateCharCounter(field, counterEl) {
    if (!field || !counterEl) return;
    const maxLen = parseInt(field.getAttribute('maxlength'), 10);
    if (!maxLen) return;
    const len = (field.value || '').length;
    counterEl.textContent = len + ' / ' + maxLen + ' caracteres';
    counterEl.classList.remove('near-limit', 'at-limit');
    if (len >= maxLen) {
      counterEl.classList.add('at-limit');
    } else if (len >= Math.floor(maxLen * 0.85)) {
      counterEl.classList.add('near-limit');
    }
  }

  function attachCharCounter(field) {
    const isText = field.tagName === 'TEXTAREA' || (field.tagName === 'INPUT' && field.type === 'text');
    const maxLenAttr = field.getAttribute('maxlength');
    if (!isText || !maxLenAttr) return;
    const maxLen = parseInt(maxLenAttr, 10);
    if (Number.isNaN(maxLen) || maxLen < 10) return;

    const group = field.closest('.form-group') || field.parentElement;
    if (!group || group.querySelector('.char-counter[data-counter-for="' + (field.id || field.name) + '"]')) {
      return;
    }

    const counter = document.createElement('div');
    counter.className = 'char-counter';
    counter.setAttribute('data-counter-for', field.id || field.name || '');

    const errEl = group.querySelector('.field-error');
    if (errEl) {
      errEl.insertAdjacentElement('beforebegin', counter);
    } else {
      field.insertAdjacentElement('afterend', counter);
    }

    updateCharCounter(field, counter);
    field.addEventListener('input', function () {
      updateCharCounter(field, counter);
    });
  }

  function refreshCountersIn(container) {
    if (!container) return;
    container.querySelectorAll('input[type="text"][maxlength], textarea[maxlength]').forEach(function (field) {
      const group = field.closest('.form-group') || field.parentElement;
      if (!group) return;
      const counter = group.querySelector('.char-counter');
      if (counter) updateCharCounter(field, counter);
    });
  }

  function attachNumericGuard(field) {
    if (field.type !== 'number') return;
    field.addEventListener('keydown', function (e) {
      if (e.key === 'e' || e.key === 'E' || e.key === '+') {
        e.preventDefault();
      }
      if (e.key === '-' && field.min !== '' && Number(field.min) >= 0) {
        e.preventDefault();
      }
    });
    if (field.max !== '') {
      const maxNum = Number(field.max);
      if (!Number.isNaN(maxNum) && maxNum > 0) {
        const maxDigits = String(Math.floor(maxNum)).length;
        field.addEventListener('input', function () {
          let raw = String(field.value || '');
          const parts = raw.split('.');
          if (parts[0].replace('-', '').length > maxDigits) {
            const sign = parts[0].startsWith('-') ? '-' : '';
            const trimmedInt = parts[0].replace('-', '').slice(0, maxDigits);
            field.value = parts.length > 1 ? sign + trimmedInt + '.' + parts[1] : sign + trimmedInt;
          }
        });
      }
    }
  }

  function attachFormValidation(form) {
    form.setAttribute('novalidate', 'novalidate');
    const fields = form.querySelectorAll('input, select, textarea');

    fields.forEach(function (field) {
      attachCharCounter(field);
      attachNumericGuard(field);

      field.addEventListener('blur', function () {
        validateField(field);
      });
      field.addEventListener('input', function () {
        if (field.classList.contains('is-invalid') || field.dataset.live === 'true') {
          validateField(field);
        }
        // Si otro campo depende de este (match / dateAfter), revalidar el dependiente
        if (field.id) {
          form.querySelectorAll('[data-match="' + field.id + '"], [data-date-after="' + field.id + '"]').forEach(function (dep) {
            if (dep.value) validateField(dep);
          });
        }
      });
      if (field.tagName === 'SELECT') {
        field.addEventListener('change', function () {
          validateField(field);
        });
      }
    });

    form.addEventListener('submit', function (e) {
      let allValid = true;
      let firstInvalid = null;

      fields.forEach(function (field) {
        const ok = validateField(field);
        if (!ok) {
          allValid = false;
          if (!firstInvalid) firstInvalid = field;
        }
      });

      if (!allValid) {
        e.preventDefault();
        if (firstInvalid) {
          firstInvalid.focus();
          firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
        return false;
      }

      // Confirmación personalizada con SweetAlert2
      if (form.dataset.confirmMsg) {
        if (form.dataset.confirmed === 'true') {
          delete form.dataset.confirmed;
        } else {
          e.preventDefault();
          const submitter = e.submitter || null;
          safariConfirm({
            title: form.dataset.confirmTitle || 'Confirmar acción',
            text: form.dataset.confirmMsg,
            icon: form.dataset.confirmIcon || 'warning',
            confirmButtonText: form.dataset.confirmBtn || 'Sí, confirmar',
            confirmButtonColor: form.dataset.confirmColor || '#C62828'
          }).then(function (ok) {
            if (ok) {
              form.dataset.confirmed = 'true';
              if (typeof form.requestSubmit === 'function') {
                form.requestSubmit(submitter || undefined);
              } else {
                form.submit();
              }
            }
          });
          return false;
        }
      }

      // Prevención de doble envío táctil
      const submitBtn = form.querySelector('button[type="submit"]');
      if (submitBtn && !submitBtn.disabled) {
        submitBtn.dataset.originalText = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = '⏳ Procesando...';
      }
      return true;
    });
  }

  function safariConfirm(opts) {
    const cfg = opts || {};
    if (window.Swal && typeof window.Swal.fire === 'function') {
      return window.Swal.fire({
        title: cfg.title || 'Confirmar acción',
        text: cfg.text || '',
        icon: cfg.icon || 'warning',
        showCancelButton: true,
        confirmButtonText: cfg.confirmButtonText || 'Sí, confirmar',
        cancelButtonText: cfg.cancelButtonText || 'Cancelar',
        confirmButtonColor: cfg.confirmButtonColor || '#2E4A2D',
        cancelButtonColor: '#6C757D',
        reverseButtons: true,
        focusCancel: true
      }).then(function (result) {
        return Boolean(result && result.isConfirmed);
      });
    }
    return Promise.resolve(window.confirm(cfg.text || cfg.title || '¿Confirma esta acción?'));
  }

  function safariAlert(opts) {
    const cfg = opts || {};
    if (window.Swal && typeof window.Swal.fire === 'function') {
      return window.Swal.fire({
        title: cfg.title || 'Aviso del sistema',
        text: cfg.text || '',
        icon: cfg.icon || 'info',
        confirmButtonText: cfg.confirmButtonText || 'Entendido',
        confirmButtonColor: cfg.confirmButtonColor || '#2E4A2D'
      });
    }
    window.alert(cfg.text || cfg.title || '');
    return Promise.resolve();
  }

  function safariConfirmTextInput(opts) {
    const cfg = opts || {};
    const expected = String(cfg.expectedWord || 'CERRAR').trim().toUpperCase();
    if (window.Swal && typeof window.Swal.fire === 'function') {
      return window.Swal.fire({
        title: cfg.title || 'Segunda validación requerida',
        text: cfg.text || ('Escriba "' + expected + '" para confirmar.'),
        icon: cfg.icon || 'warning',
        input: 'text',
        inputPlaceholder: 'Escriba ' + expected + ' aquí...',
        inputAttributes: { autocapitalize: 'characters', autocomplete: 'off', maxlength: '30' },
        showCancelButton: true,
        confirmButtonText: cfg.confirmButtonText || 'Confirmar',
        cancelButtonText: 'Cancelar',
        confirmButtonColor: cfg.confirmButtonColor || '#C62828',
        cancelButtonColor: '#6C757D',
        reverseButtons: true,
        preConfirm: function (val) {
          if (String(val || '').trim().toUpperCase() !== expected) {
            window.Swal.showValidationMessage('Debe escribir exactamente la palabra "' + expected + '".');
            return false;
          }
          return true;
        }
      }).then(function (res) {
        return Boolean(res && res.isConfirmed);
      });
    }
    const typed = window.prompt(cfg.text || ('Escriba ' + expected + ':'), '');
    return Promise.resolve(String(typed || '').trim().toUpperCase() === expected);
  }

  function safariPromptMotivo(opts) {
    const cfg = opts || {};
    const minLen = cfg.minLength || 5;
    const maxLen = cfg.maxLength || 180;
    if (window.Swal && typeof window.Swal.fire === 'function') {
      return window.Swal.fire({
        title: cfg.title || 'Indicar motivo',
        text: cfg.text || '',
        icon: cfg.icon || 'warning',
        input: 'text',
        inputPlaceholder: cfg.placeholder || 'Detalle el motivo (mínimo ' + minLen + ' caracteres)...',
        inputAttributes: { maxlength: String(maxLen) },
        showCancelButton: true,
        confirmButtonText: cfg.confirmButtonText || 'Confirmar',
        cancelButtonText: 'Cancelar',
        confirmButtonColor: cfg.confirmButtonColor || '#C62828',
        cancelButtonColor: '#6C757D',
        reverseButtons: true,
        preConfirm: function (val) {
          const clean = String(val || '').trim();
          if (clean.length < minLen || clean.length > maxLen) {
            window.Swal.showValidationMessage('El motivo debe tener entre ' + minLen + ' y ' + maxLen + ' caracteres.');
            return false;
          }
          return clean;
        }
      }).then(function (res) {
        return (res && res.isConfirmed) ? res.value : null;
      });
    }
    const typed = window.prompt(cfg.text || 'Motivo:', '');
    if (!typed) return Promise.resolve(null);
    const clean = typed.trim();
    return Promise.resolve(clean.length >= minLen ? clean : null);
  }

  let liveTimersStarted = false;
  function updateAllLiveTimers() {
    const now = Date.now();
    document.querySelectorAll('.live-timer[data-start]').forEach(function (el) {
      const startMs = Date.parse(el.dataset.start);
      if (Number.isNaN(startMs)) return;
      const totalSec = Math.max(0, Math.floor((now - startMs) / 1000));
      const hrs = Math.floor(totalSec / 3600);
      const mins = Math.floor((totalSec % 3600) / 60);
      const secs = totalSec % 60;
      const pad = function (n) { return n < 10 ? '0' + n : String(n); };
      const formatted = hrs > 0
        ? hrs + ':' + pad(mins) + ':' + pad(secs)
        : pad(mins) + ':' + pad(secs);
      const prefix = el.dataset.prefix !== undefined ? el.dataset.prefix : '⏱️ ';
      el.textContent = prefix + formatted;
      if (el.dataset.threshold !== 'false') {
        el.classList.remove('timer-warn', 'timer-urgent');
        const totalMins = Math.floor(totalSec / 60);
        if (totalMins >= 20) el.classList.add('timer-urgent');
        else if (totalMins >= 10) el.classList.add('timer-warn');
      }
    });
  }

  function startLiveTimers() {
    updateAllLiveTimers();
    if (!liveTimersStarted) {
      liveTimersStarted = true;
      setInterval(updateAllLiveTimers, 1000);
    }
  }

  // Helpers globales para modales táctiles, notificaciones y sonido operativo
  function isSoundEnabled() {
    try {
      return localStorage.getItem('safari_sonido') !== 'off';
    } catch (e) {
      return true;
    }
  }

  function updateSoundButton(btn) {
    if (!btn) return;
    const on = isSoundEnabled();
    btn.innerHTML = on ? '🔊 Sonido: ON' : '🔇 Sonido: OFF';
    btn.classList.toggle('btn-outline', on);
    btn.classList.toggle('btn-secondary', !on);
  }

  function playChime(kind, repeatCount) {
    if (!isSoundEnabled()) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      const ctx = new Ctx();
      if (ctx.state === 'suspended' && typeof ctx.resume === 'function') {
        ctx.resume().catch(function () {});
      }
      const now = ctx.currentTime;
      const freqs = kind === 'ready' ? [587.33, 880.0, 1046.5] : [523.25, 659.25];
      const veces = Math.max(1, Number(repeatCount) || 3);
      const noteStep = 0.10;
      const cycleGap = kind === 'ready' ? 0.55 : 0.48;

      for (let rep = 0; rep < veces; rep++) {
        const repOffset = rep * cycleGap;
        freqs.forEach(function (freq, idx) {
          const t0 = now + repOffset + idx * noteStep;
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, t0);
          gain.gain.setValueAtTime(0.001, t0);
          gain.gain.exponentialRampToValueAtTime(0.14, t0 + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.22);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(t0);
          osc.stop(t0 + 0.24);
        });
      }

      const totalMs = Math.ceil((veces * cycleGap + 0.4) * 1000);
      setTimeout(function () {
        if (ctx.state !== 'closed' && typeof ctx.close === 'function') {
          ctx.close().catch(function () {});
        }
      }, totalMs);
    } catch (e) {
      // Ignorar si el navegador aún requiere interacción previa para audio
    }
  }

  function showToast(message, type) {
    if (!message) return;
    let container = document.getElementById('safari-toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'safari-toast-container';
      container.className = 'safari-toast-container';
      container.setAttribute('role', 'status');
      container.setAttribute('aria-live', 'polite');
      document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    const variant = type === 'warning' ? 'toast-warning' : (type === 'info' ? 'toast-info' : 'toast-success');
    toast.className = 'safari-toast ' + variant;

    const span = document.createElement('span');
    span.textContent = message;
    const btnClose = document.createElement('button');
    btnClose.type = 'button';
    btnClose.className = 'safari-toast-close';
    btnClose.setAttribute('aria-label', 'Cerrar notificación');
    btnClose.textContent = '×';
    btnClose.onclick = function () { toast.remove(); };

    toast.appendChild(span);
    toast.appendChild(btnClose);
    container.appendChild(toast);

    setTimeout(function () {
      if (toast.parentElement) toast.remove();
    }, 7000);
  }

  window.SafariUI = {
    openModal: function (id) {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.add('open');
      el.style.display = 'flex';
      refreshCountersIn(el);
      const firstInput = el.querySelector('input:not([type="hidden"]), select, textarea');
      if (firstInput) setTimeout(function () { firstInput.focus(); }, 60);
    },
    closeModal: function (id) {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.remove('open');
      el.style.display = 'none';
    },
    hasOpenModal: function () {
      return Boolean(document.querySelector('.modal-overlay.open') || document.querySelector('.swal2-container'));
    },
    confirm: safariConfirm,
    alert: safariAlert,
    confirmTextInput: safariConfirmTextInput,
    promptMotivo: safariPromptMotivo,
    startLiveTimers: startLiveTimers,
    updateLiveTimers: updateAllLiveTimers,
    isSoundEnabled: isSoundEnabled,
    toggleSound: function (btn) {
      try {
        const next = isSoundEnabled() ? 'off' : 'on';
        localStorage.setItem('safari_sonido', next);
      } catch (e) {}
      updateSoundButton(btn);
      if (isSoundEnabled()) playChime('ready', 1);
    },
    updateSoundButton: updateSoundButton,
    playChime: playChime,
    showToast: showToast,
    validateField: validateField,
    setFieldState: setFieldState
  };

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('form[data-validate="true"]').forEach(attachFormValidation);
    // Formularios con data-confirm-msg sin data-validate="true"
    document.querySelectorAll('form[data-confirm-msg]:not([data-validate="true"])').forEach(function (form) {
      form.addEventListener('submit', function (e) {
        if (form.dataset.confirmed === 'true') {
          delete form.dataset.confirmed;
          return true;
        }
        e.preventDefault();
        const submitter = e.submitter || null;
        safariConfirm({
          title: form.dataset.confirmTitle || 'Confirmar acción',
          text: form.dataset.confirmMsg,
          icon: form.dataset.confirmIcon || 'warning',
          confirmButtonText: form.dataset.confirmBtn || 'Sí, confirmar',
          confirmButtonColor: form.dataset.confirmColor || '#C62828'
        }).then(function (ok) {
          if (ok) {
            form.dataset.confirmed = 'true';
            if (typeof form.requestSubmit === 'function') {
              form.requestSubmit(submitter || undefined);
            } else {
              form.submit();
            }
          }
        });
        return false;
      });
    });
    // Adjuntar contadores y guardas numéricas también en inputs fuera de form[data-validate] (ej. modales POS)
    document.querySelectorAll('input[type="text"][maxlength], textarea[maxlength]').forEach(attachCharCounter);
    document.querySelectorAll('input[type="number"]').forEach(attachNumericGuard);

    document.querySelectorAll('[data-sound-toggle="true"]').forEach(updateSoundButton);
    startLiveTimers();

    try {
      const pendingRaw = sessionStorage.getItem('safari_pending_toast');
      if (pendingRaw) {
        sessionStorage.removeItem('safari_pending_toast');
        const pending = JSON.parse(pendingRaw);
        if (pending && pending.message) {
          showToast(pending.message, pending.type || 'success');
          playChime(pending.kind || 'ready');
        }
      }
    } catch (e) {}

    // Cerrar modales al tocar fuera del diálogo
    document.querySelectorAll('.modal-overlay').forEach(function (overlay) {
      overlay.addEventListener('click', function (e) {
        if (e.target === overlay) {
          overlay.classList.remove('open');
          overlay.style.display = 'none';
        }
      });
    });

    // Cerrar modales con tecla Escape
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        document.querySelectorAll('.modal-overlay.open').forEach(function (overlay) {
          overlay.classList.remove('open');
          overlay.style.display = 'none';
        });
      }
    });
  });
})();
