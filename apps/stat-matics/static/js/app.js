(() => {
  const form = document.getElementById('upload-form');
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('csv-file');
  const fileLabelText = document.getElementById('file-label-text');
  const submitBtn = document.getElementById('submit-btn');
  const clearBtn = document.getElementById('clear-btn');
  const exportCsvBtn = document.getElementById('export-csv-btn');
  const exportJsonBtn = document.getElementById('export-json-btn');
  const loadingEl = document.getElementById('loading-indicator');
  const errorEl = document.getElementById('error-banner');
  const resultsEl = document.getElementById('results-section');

  const statsSearch = document.getElementById('stats-search');
  const schemaFilter = document.getElementById('schema-type-filter');
  const previewLimitSelect = document.getElementById('preview-limit');

  const chartMetricSelect = document.getElementById('chart-metric-select');
  const histColSelect = document.getElementById('hist-col-select');
  const groupColSelect = document.getElementById('group-col-select');
  const groupMetricSelect = document.getElementById('group-metric-select');

  let currentReport = null;
  let sortState = { key: 'column', direction: 'asc' };

  let numericChartInstance = null;
  let histChartInstance = null;
  let outlierChartInstance = null;
  let groupChartInstance = null;

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatCell(value) {
    if (value === null || value === undefined || value === '') {
      return '<span class="null-val">null</span>';
    }
    return escapeHtml(value);
  }

  function showError(message) {
    errorEl.textContent = message;
    errorEl.classList.remove('hidden');
  }

  function clearError() {
    errorEl.textContent = '';
    errorEl.classList.add('hidden');
  }

  function setLoading(isLoading) {
    loadingEl.classList.toggle('hidden', !isLoading);
    submitBtn.disabled = isLoading;
    fileInput.disabled = isLoading;
  }

  function updateSelectedFileLabel() {
    if (fileInput.files && fileInput.files.length > 0) {
      const f = fileInput.files[0];
      const kb = (f.size / 1024).toFixed(1);
      fileLabelText.textContent = `${f.name} (${kb} KB)`;
    } else {
      fileLabelText.textContent = 'Choose CSV file...';
    }
  }

  function destroyCharts() {
    [
      numericChartInstance,
      histChartInstance,
      outlierChartInstance,
      groupChartInstance,
    ].forEach((inst) => {
      if (inst) inst.destroy();
    });
    numericChartInstance = null;
    histChartInstance = null;
    outlierChartInstance = null;
    groupChartInstance = null;
  }

  fileInput.addEventListener('change', () => {
    clearError();
    updateSelectedFileLabel();
  });

  ['dragenter', 'dragover'].forEach((eventName) => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.add('is-dragover');
    });
  });

  ['dragleave', 'dragend', 'drop'].forEach((eventName) => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (
        eventName === 'drop' &&
        e.dataTransfer &&
        e.dataTransfer.files.length > 0
      ) {
        fileInput.files = e.dataTransfer.files;
        clearError();
        updateSelectedFileLabel();
      }
      if (
        eventName === 'dragleave' ||
        eventName === 'dragend' ||
        eventName === 'drop'
      ) {
        dropzone.classList.remove('is-dragover');
      }
    });
  });

  function toggleActionButtons(visible) {
    clearBtn.classList.toggle('hidden', !visible);
    exportCsvBtn.classList.toggle('hidden', !visible);
    exportJsonBtn.classList.toggle('hidden', !visible);
  }

  clearBtn.addEventListener('click', () => {
    form.reset();
    currentReport = null;
    destroyCharts();
    clearError();
    updateSelectedFileLabel();
    resultsEl.classList.add('hidden');
    toggleActionButtons(false);
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearError();

    if (!fileInput.files || fileInput.files.length === 0) {
      showError('Please select a .csv file before running analysis.');
      return;
    }

    const selectedFile = fileInput.files[0];
    if (!selectedFile.name.toLowerCase().endsWith('.csv')) {
      showError('Only .csv files are supported.');
      return;
    }

    const formData = new FormData();
    formData.append('file', selectedFile);

    setLoading(true);
    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        body: formData,
      });

      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail || `Server error (${response.status}).`);
      }

      currentReport = payload;
      statsSearch.value = '';
      schemaFilter.value = 'all';
      chartMetricSelect.value = 'mean';
      sortState = { key: 'column', direction: 'asc' };

      populateSelectors(currentReport);
      renderAll(currentReport);
      resultsEl.classList.remove('hidden');
      toggleActionButtons(true);
    } catch (err) {
      showError(err.message || 'Unexpected error while analyzing CSV.');
      resultsEl.classList.add('hidden');
      toggleActionButtons(false);
    } finally {
      setLoading(false);
    }
  });

  function populateSelectors(data) {
    const numCols = (data.numeric_stats || []).map((s) => s.column);
    histColSelect.innerHTML = numCols.length
      ? numCols
          .map(
            (c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`
          )
          .join('')
      : '<option value="">No numeric columns</option>';

    const gb = data.group_by || { group_columns: [], numeric_columns: [] };
    groupColSelect.innerHTML = gb.group_columns.length
      ? gb.group_columns
          .map(
            (c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`
          )
          .join('')
      : '<option value="">No categorical group columns</option>';

    groupMetricSelect.innerHTML = gb.numeric_columns.length
      ? gb.numeric_columns
          .flatMap((c) => [
            `<option value="${escapeHtml(c)}__mean">${escapeHtml(
              c
            )} (Mean)</option>`,
            `<option value="${escapeHtml(c)}__median">${escapeHtml(
              c
            )} (Median)</option>`,
            `<option value="${escapeHtml(c)}__sum">${escapeHtml(
              c
            )} (Sum)</option>`,
          ])
          .join('')
      : '<option value="">No numeric metrics</option>';
  }

  function renderAll(data) {
    document.getElementById('kpi-file').textContent = data.filename;
    document.getElementById(
      'kpi-file-meta'
    ).textContent = `${data.file_size_kb} KB`;
    document.getElementById('kpi-rows').textContent = Number(
      data.rows
    ).toLocaleString();
    document.getElementById('kpi-rows-sub').textContent = `${Number(
      data.duplicate_rows || 0
    ).toLocaleString()} duplicate rows`;
    document.getElementById('kpi-cols').textContent = Number(
      data.columns
    ).toLocaleString();
    document.getElementById('kpi-num').textContent = `${Number(
      data.numeric_column_count
    ).toLocaleString()} numeric`;
    document.getElementById(
      'kpi-completeness'
    ).textContent = `${data.completeness_pct}%`;
    document.getElementById('kpi-missing').textContent = `${Number(
      data.total_missing
    ).toLocaleString()} missing cells`;

    renderNumericStats(data.numeric_stats || []);
    renderCorrelationTable(data.correlation || { columns: [], matrix: [] });
    renderGroupBySection(data.group_by || {});
    renderSchemaTable(data.column_overview || []);
    renderPreviewTable(data.preview_headers || [], data.preview_rows || []);
    renderCharts(data);
  }

  function baseChartOptions(horizontal = false) {
    return {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: horizontal ? 'y' : 'x',
      plugins: { legend: { display: false } },
      scales: {
        x: {
          ticks: { color: '#475569', font: { size: 11 } },
          grid: { color: horizontal ? '#e2e8f0' : 'transparent' },
        },
        y: {
          ticks: { color: '#475569', font: { size: 11 } },
          grid: { color: horizontal ? 'transparent' : '#e2e8f0' },
        },
      },
    };
  }

  function renderCharts(data) {
    if (typeof Chart === 'undefined') return;
    destroyCharts();

    const numRows = data.numeric_stats || [];
    const metricKey = chartMetricSelect.value;
    const metricLabel =
      chartMetricSelect.options[chartMetricSelect.selectedIndex]?.text ||
      metricKey;

    // 1. Numeric Metric Bar Chart
    numericChartInstance = new Chart(
      document.getElementById('numeric-metric-chart').getContext('2d'),
      {
        type: 'bar',
        data: {
          labels: numRows.map((r) => r.column),
          datasets: [
            {
              label: metricLabel,
              data: numRows.map((r) =>
                typeof r[metricKey] === 'number' ? r[metricKey] : 0
              ),
              backgroundColor: '#1d4ed8',
              borderColor: '#1e40af',
              borderWidth: 1,
              borderRadius: 2,
            },
          ],
        },
        options: baseChartOptions(false),
      }
    );

    // 2. Histogram Chart
    const selectedHistCol = histColSelect.value;
    const histData = (data.histograms && data.histograms[selectedHistCol]) || {
      labels: [],
      counts: [],
    };
    histChartInstance = new Chart(
      document.getElementById('histogram-chart').getContext('2d'),
      {
        type: 'bar',
        data: {
          labels: histData.labels,
          datasets: [
            {
              label: `${selectedHistCol} Frequency`,
              data: histData.counts,
              backgroundColor: '#0284c7',
              borderColor: '#0369a1',
              borderWidth: 1,
              borderRadius: 2,
            },
          ],
        },
        options: baseChartOptions(false),
      }
    );

    // 3. Outlier Count Chart (1.5x IQR rule)
    outlierChartInstance = new Chart(
      document.getElementById('outliers-chart').getContext('2d'),
      {
        type: 'bar',
        data: {
          labels: numRows.map((r) => r.column),
          datasets: [
            {
              label: 'Outliers (1.5x IQR)',
              data: numRows.map((r) => Number(r.outliers) || 0),
              backgroundColor: '#b45309',
              borderColor: '#92400e',
              borderWidth: 1,
              borderRadius: 2,
            },
          ],
        },
        options: baseChartOptions(true),
      }
    );

    // 4. Grouped Metric Chart
    renderGroupChart(data.group_by);
  }

  function renderGroupChart(gb) {
    if (groupChartInstance) {
      groupChartInstance.destroy();
      groupChartInstance = null;
    }
    const gcol = groupColSelect.value;
    const metricKey = groupMetricSelect.value;
    const rows = (gb && gb.data && gb.data[gcol]) || [];

    groupChartInstance = new Chart(
      document.getElementById('group-chart').getContext('2d'),
      {
        type: 'bar',
        data: {
          labels: rows.map((r) => r.group),
          datasets: [
            {
              label: metricKey,
              data: rows.map((r) =>
                typeof r[metricKey] === 'number' ? r[metricKey] : 0
              ),
              backgroundColor: '#047857',
              borderColor: '#065f46',
              borderWidth: 1,
              borderRadius: 2,
            },
          ],
        },
        options: baseChartOptions(false),
      }
    );
  }

  chartMetricSelect.addEventListener('change', () => {
    if (currentReport) renderCharts(currentReport);
  });
  histColSelect.addEventListener('change', () => {
    if (currentReport) renderCharts(currentReport);
  });
  groupColSelect.addEventListener('change', () => {
    if (currentReport) {
      renderGroupBySection(currentReport.group_by);
      renderGroupChart(currentReport.group_by);
    }
  });
  groupMetricSelect.addEventListener('change', () => {
    if (currentReport) {
      renderGroupChart(currentReport.group_by);
    }
  });

  function getSortedNumericStats(rows) {
    const query = statsSearch.value.trim().toLowerCase();
    const filtered = query
      ? rows.filter((r) => String(r.column).toLowerCase().includes(query))
      : rows.slice();

    const { key, direction } = sortState;
    const mult = direction === 'asc' ? 1 : -1;

    filtered.sort((a, b) => {
      const av = a[key];
      const bv = b[key];
      if (av === null || av === undefined) return 1;
      if (bv === null || bv === undefined) return -1;
      if (typeof av === 'number' && typeof bv === 'number') {
        return (av - bv) * mult;
      }
      return String(av).localeCompare(String(bv)) * mult;
    });

    return filtered;
  }

  function renderNumericStats(rows) {
    const tbody = document.querySelector('#stats-table tbody');
    const sorted = getSortedNumericStats(rows);

    if (sorted.length === 0) {
      tbody.innerHTML =
        '<tr><td colspan="16" class="empty-state">No matching numeric columns found.</td></tr>';
      return;
    }

    tbody.innerHTML = sorted
      .map(
        (s) => `
          <tr>
            <td class="col-name">${escapeHtml(s.column)}</td>
            <td>${Number(s.count).toLocaleString()}</td>
            <td>${Number(s.missing).toLocaleString()}</td>
            <td>${formatCell(s.mean)}</td>
            <td>${formatCell(s.median)}</td>
            <td>${formatCell(s.std)}</td>
            <td>${formatCell(s.cv_pct)}</td>
            <td>${formatCell(s.min)}</td>
            <td>${formatCell(s.q25)}</td>
            <td>${formatCell(s.q75)}</td>
            <td>${formatCell(s.iqr)}</td>
            <td>${formatCell(s.max)}</td>
            <td>${formatCell(s.skew)}</td>
            <td>${formatCell(s.kurtosis)}</td>
            <td>${Number(s.outliers).toLocaleString()}</td>
          </tr>
        `
      )
      .join('');
  }

  document.querySelectorAll('#stats-table thead th.sortable').forEach((th) => {
    th.addEventListener('click', () => {
      const key = th.dataset.sortKey;
      if (!key || !currentReport) return;
      if (sortState.key === key) {
        sortState.direction = sortState.direction === 'asc' ? 'desc' : 'asc';
      } else {
        sortState.key = key;
        sortState.direction = 'asc';
      }
      renderNumericStats(currentReport.numeric_stats || []);
    });
  });

  statsSearch.addEventListener('input', () => {
    if (currentReport) {
      renderNumericStats(currentReport.numeric_stats || []);
      renderSchemaTable(currentReport.column_overview || []);
    }
  });

  function corrColor(val) {
    if (typeof val !== 'number') return 'transparent';
    const alpha = Math.min(Math.abs(val) * 0.35, 0.35);
    return val >= 0
      ? `rgba(29, 78, 216, ${alpha.toFixed(2)})`
      : `rgba(185, 28, 28, ${alpha.toFixed(2)})`;
  }

  function renderCorrelationTable(corr) {
    const wrap = document.getElementById('correlation-table-wrap');
    const cols = corr.columns || [];
    const matrix = corr.matrix || [];

    if (cols.length < 2) {
      wrap.innerHTML =
        '<div class="empty-state">At least two numeric columns are required for a correlation matrix.</div>';
      return;
    }

    const headHtml = `<th>Column</th>${cols
      .map((c) => `<th>${escapeHtml(c)}</th>`)
      .join('')}`;
    const bodyHtml = cols
      .map((rowCol, i) => {
        const cells = matrix[i]
          .map((val) => {
            const bg = corrColor(val);
            return `<td class="corr-cell" style="background-color:${bg};">${formatCell(
              val
            )}</td>`;
          })
          .join('');
        return `<tr><td class="col-name">${escapeHtml(
          rowCol
        )}</td>${cells}</tr>`;
      })
      .join('');

    wrap.innerHTML = `
      <table class="data-table">
        <thead><tr>${headHtml}</tr></thead>
        <tbody>${bodyHtml}</tbody>
      </table>
    `;
  }

  function renderGroupBySection(gb) {
    const wrap = document.getElementById('groupby-table-wrap');
    const gcol = groupColSelect.value;
    const rows = (gb && gb.data && gb.data[gcol]) || [];
    const numCols = (gb && gb.numeric_columns) || [];

    if (!gcol || !rows.length) {
      wrap.innerHTML =
        '<div class="empty-state">No categorical columns with 2–25 unique values detected for grouping.</div>';
      return;
    }

    const metricHeaders = numCols
      .map((c) => `<th>${escapeHtml(c)} (Mean)</th>`)
      .join('');
    const headHtml = `<th>${escapeHtml(
      gcol
    )}</th><th>Rows</th>${metricHeaders}`;
    const bodyHtml = rows
      .map((r) => {
        const vals = numCols
          .map((c) => `<td>${formatCell(r[`${c}__mean`])}</td>`)
          .join('');
        return `<tr><td class="col-name">${escapeHtml(
          r.group
        )}</td><td>${Number(r.rows).toLocaleString()}</td>${vals}</tr>`;
      })
      .join('');

    wrap.innerHTML = `
      <table class="data-table">
        <thead><tr>${headHtml}</tr></thead>
        <tbody>${bodyHtml}</tbody>
      </table>
    `;
  }

  function renderSchemaTable(columns) {
    const tbody = document.querySelector('#schema-table tbody');
    const filterVal = schemaFilter.value;
    const query = statsSearch.value.trim().toLowerCase();

    const filtered = columns.filter((col) => {
      const dtypeLower = String(col.dtype).toLowerCase();
      const isNum = dtypeLower.includes('int') || dtypeLower.includes('float');
      if (filterVal === 'numeric' && !isNum) return false;
      if (filterVal === 'non-numeric' && isNum) return false;
      if (query && !String(col.column).toLowerCase().includes(query))
        return false;
      return true;
    });

    if (filtered.length === 0) {
      tbody.innerHTML =
        '<tr><td colspan="5" class="empty-state">No columns match the active filter.</td></tr>';
      return;
    }

    tbody.innerHTML = filtered
      .map((c) => {
        const hasMissing = Number(c.missing) > 0;
        const pillClass = hasMissing ? 'pill-warn' : 'pill-clean';
        const pillText = hasMissing ? `${c.missing_pct}% missing` : 'Complete';
        return `
          <tr>
            <td class="col-name">${escapeHtml(c.column)}</td>
            <td><code>${escapeHtml(c.dtype)}</code></td>
            <td>${Number(c.missing).toLocaleString()}</td>
            <td>${Number(c.unique).toLocaleString()}</td>
            <td><span class="pill ${pillClass}">${escapeHtml(
          pillText
        )}</span></td>
          </tr>
        `;
      })
      .join('');
  }

  schemaFilter.addEventListener('change', () => {
    if (currentReport) {
      renderSchemaTable(currentReport.column_overview || []);
    }
  });

  function renderPreviewTable(headers, rows) {
    const wrap = document.getElementById('preview-table-wrap');
    if (!headers.length || !rows.length) {
      wrap.innerHTML =
        '<div class="empty-state">No preview rows available.</div>';
      return;
    }

    const limitVal = previewLimitSelect.value;
    const slicedRows =
      limitVal === 'all' ? rows : rows.slice(0, Number(limitVal));

    const theadHtml = headers.map((h) => `<th>${escapeHtml(h)}</th>`).join('');
    const tbodyHtml = slicedRows
      .map(
        (row) =>
          `<tr>${headers
            .map((h) => `<td>${formatCell(row[h])}</td>`)
            .join('')}</tr>`
      )
      .join('');

    wrap.innerHTML = `
      <table class="data-table">
        <thead><tr>${theadHtml}</tr></thead>
        <tbody>${tbodyHtml}</tbody>
      </table>
    `;
  }

  previewLimitSelect.addEventListener('change', () => {
    if (currentReport) {
      renderPreviewTable(
        currentReport.preview_headers || [],
        currentReport.preview_rows || []
      );
    }
  });
})();
