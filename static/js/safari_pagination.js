/**
 * Librería local de paginación reutilizable para tablas - Parque Safari
 * Permite escribir directamente el número de página y la cantidad de ítems por página (10, 20, 50 o personalizado).
 */
(function () {
  'use strict';

  function attachPaginator(tableEl, opts) {
    if (!tableEl) return null;
    if (tableEl._paginator) {
      tableEl._paginator.refresh();
      return tableEl._paginator;
    }

    const tbody = tableEl.querySelector('tbody');
    if (!tbody) return null;

    const options = opts || {};
    const defaultSize = parseInt(tableEl.dataset.pageSize || options.pageSize || '10', 10) || 10;
    let pageSize = Math.max(1, Math.min(200, defaultSize));
    let currentPage = 1;

    const wrapper = tableEl.closest('.table-responsive') || tableEl;
    const bar = document.createElement('div');
    bar.className = 'safari-pagination-bar';
    bar.setAttribute('role', 'navigation');
    bar.setAttribute('aria-label', 'Paginación de tabla');
    wrapper.insertAdjacentElement('afterend', bar);

    // Zona izquierda: Resumen y selector editable de cantidad por página
    const leftGroup = document.createElement('div');
    leftGroup.className = 'safari-page-left';

    const infoSpan = document.createElement('span');
    infoSpan.className = 'safari-page-info';

    const sizeWrap = document.createElement('div');
    sizeWrap.className = 'safari-size-wrap';

    const sizeLbl = document.createElement('label');
    sizeLbl.textContent = 'Mostrar:';
    sizeLbl.style.fontWeight = '800';

    const sizeInput = document.createElement('input');
    sizeInput.type = 'number';
    sizeInput.min = '1';
    sizeInput.max = '200';
    sizeInput.value = String(pageSize);
    sizeInput.className = 'form-control safari-size-input';
    sizeInput.setAttribute('aria-label', 'Cantidad de ítems por página');
    sizeInput.title = 'Escriba cuántos ítems desea ver por página y presione Enter';

    const presetsWrap = document.createElement('div');
    presetsWrap.className = 'safari-size-presets';
    [10, 20, 50].forEach(function (n) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'safari-page-preset';
      b.dataset.size = String(n);
      b.textContent = String(n);
      b.title = 'Mostrar ' + n + ' registros por página';
      b.onclick = function () {
        setPageSize(n);
      };
      presetsWrap.appendChild(b);
    });

    sizeWrap.appendChild(sizeLbl);
    sizeWrap.appendChild(sizeInput);
    sizeWrap.appendChild(presetsWrap);
    leftGroup.appendChild(infoSpan);
    leftGroup.appendChild(sizeWrap);

    // Zona derecha: Navegación y entrada editable de número de página
    const rightGroup = document.createElement('div');
    rightGroup.className = 'safari-page-right';

    const btnFirst = document.createElement('button');
    btnFirst.type = 'button';
    btnFirst.className = 'safari-page-btn';
    btnFirst.textContent = '«';
    btnFirst.title = 'Primera página';

    const btnPrev = document.createElement('button');
    btnPrev.type = 'button';
    btnPrev.className = 'safari-page-btn';
    btnPrev.textContent = '‹ Anterior';

    const pageInputWrap = document.createElement('div');
    pageInputWrap.className = 'safari-page-jump';

    const lblPag = document.createElement('span');
    lblPag.textContent = 'Página';
    lblPag.style.fontWeight = '800';

    const pageInput = document.createElement('input');
    pageInput.type = 'number';
    pageInput.min = '1';
    pageInput.value = '1';
    pageInput.className = 'form-control safari-page-input';
    pageInput.setAttribute('aria-label', 'Número de página');
    pageInput.title = 'Escriba el número de página y presione Enter';

    const totalPagesSpan = document.createElement('span');
    totalPagesSpan.className = 'safari-total-pages';
    totalPagesSpan.textContent = 'de 1';

    pageInputWrap.appendChild(lblPag);
    pageInputWrap.appendChild(pageInput);
    pageInputWrap.appendChild(totalPagesSpan);

    const btnNext = document.createElement('button');
    btnNext.type = 'button';
    btnNext.className = 'safari-page-btn';
    btnNext.textContent = 'Siguiente ›';

    const btnLast = document.createElement('button');
    btnLast.type = 'button';
    btnLast.className = 'safari-page-btn';
    btnLast.textContent = '»';
    btnLast.title = 'Última página';

    rightGroup.appendChild(btnFirst);
    rightGroup.appendChild(btnPrev);
    rightGroup.appendChild(pageInputWrap);
    rightGroup.appendChild(btnNext);
    rightGroup.appendChild(btnLast);

    bar.appendChild(leftGroup);
    bar.appendChild(rightGroup);

    function getDataRows() {
      return Array.from(tbody.querySelectorAll('tr')).filter(function (tr) {
        return !tr.classList.contains('empty-row-placeholder') && !tr.querySelector('td[colspan]');
      });
    }

    function getEmptyColspanRow() {
      return Array.from(tbody.querySelectorAll('tr')).find(function (tr) {
        return Boolean(tr.querySelector('td[colspan]'));
      }) || null;
    }

    function render() {
      const allRows = getDataRows();
      const emptyPlaceholder = getEmptyColspanRow();
      const matchingRows = allRows.filter(function (tr) {
        return tr.dataset.filterHidden !== '1';
      });

      const total = matchingRows.length;
      const totalPages = Math.max(1, Math.ceil(total / pageSize));
      if (currentPage > totalPages) currentPage = totalPages;
      if (currentPage < 1) currentPage = 1;

      const startIdx = (currentPage - 1) * pageSize;
      const endIdx = startIdx + pageSize;

      allRows.forEach(function (tr) {
        tr.style.display = 'none';
      });

      matchingRows.forEach(function (tr, idx) {
        if (idx >= startIdx && idx < endIdx) {
          tr.style.display = '';
        }
      });

      if (emptyPlaceholder) {
        emptyPlaceholder.style.display = (allRows.length === 0) ? '' : 'none';
      }

      if (total === 0) {
        infoSpan.textContent = 'Mostrando 0 de 0 registros';
      } else {
        const shownStart = startIdx + 1;
        const shownEnd = Math.min(total, endIdx);
        infoSpan.textContent = 'Mostrando ' + shownStart + '–' + shownEnd + ' de ' + total + ' registros';
      }

      pageInput.max = String(totalPages);
      pageInput.value = String(currentPage);
      totalPagesSpan.textContent = 'de ' + totalPages;
      sizeInput.value = String(pageSize);

      presetsWrap.querySelectorAll('.safari-page-preset').forEach(function (btn) {
        btn.classList.toggle('active', parseInt(btn.dataset.size, 10) === pageSize);
      });

      btnFirst.disabled = currentPage <= 1;
      btnPrev.disabled = currentPage <= 1;
      btnNext.disabled = currentPage >= totalPages;
      btnLast.disabled = currentPage >= totalPages;
      bar.style.display = allRows.length === 0 ? 'none' : 'flex';
    }

    function setPage(p) {
      const parsed = parseInt(p, 10);
      if (Number.isNaN(parsed) || parsed < 1) {
        currentPage = 1;
      } else {
        currentPage = parsed;
      }
      render();
    }

    function setPageSize(s) {
      const parsed = parseInt(s, 10);
      if (Number.isNaN(parsed) || parsed < 1) {
        pageSize = 10;
      } else {
        pageSize = Math.min(200, parsed);
      }
      currentPage = 1;
      render();
    }

    btnFirst.onclick = function () { setPage(1); };
    btnPrev.onclick = function () { setPage(currentPage - 1); };
    btnNext.onclick = function () { setPage(currentPage + 1); };
    btnLast.onclick = function () {
      const total = getDataRows().filter(function (tr) { return tr.dataset.filterHidden !== '1'; }).length;
      setPage(Math.max(1, Math.ceil(total / pageSize)));
    };

    pageInput.addEventListener('change', function () {
      setPage(pageInput.value);
    });
    pageInput.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        e.preventDefault();
        setPage(pageInput.value);
      }
    });

    sizeInput.addEventListener('change', function () {
      setPageSize(sizeInput.value);
    });
    sizeInput.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        e.preventDefault();
        setPageSize(sizeInput.value);
      }
    });

    const instance = {
      refresh: function (resetToFirst) {
        if (resetToFirst) currentPage = 1;
        render();
      },
      setPage: setPage,
      setPageSize: setPageSize
    };
    tableEl._paginator = instance;
    render();
    return instance;
  }

  window.SafariPagination = {
    attach: attachPaginator,
    refreshAll: function () {
      document.querySelectorAll('table[data-paginate="true"]').forEach(function (tbl) {
        if (tbl._paginator) tbl._paginator.refresh();
        else attachPaginator(tbl);
      });
    }
  };

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('table[data-paginate="true"]').forEach(function (tbl) {
      attachPaginator(tbl);
    });
  });
})();
