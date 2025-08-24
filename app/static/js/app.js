let map;
let markersLayer;
let routeLayer;
let startPoint = null;
let endPoint = null;
let weatherChart;
let costChart;

function initMap() {
  map = L.map('map').setView([20, 0], 2);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap'
  }).addTo(map);

  markersLayer = L.layerGroup().addTo(map);
  routeLayer = L.geoJSON(null, { style: { color: '#198754', weight: 4 } }).addTo(map);

  map.on('click', (e) => {
    if (!startPoint) {
      startPoint = e.latlng;
      L.marker(startPoint, { draggable: true }).addTo(markersLayer).on('dragend', (ev) => {
        startPoint = ev.target.getLatLng();
      });
    } else if (!endPoint) {
      endPoint = e.latlng;
      L.marker(endPoint, { draggable: true }).addTo(markersLayer).on('dragend', (ev) => {
        endPoint = ev.target.getLatLng();
      });
    } else {
      // Reset selection on third click
      clearRouteAndTempMarkers();
      startPoint = e.latlng;
      L.marker(startPoint, { draggable: true }).addTo(markersLayer).on('dragend', (ev) => {
        startPoint = ev.target.getLatLng();
      });
    }
  });
}

function clearRouteAndTempMarkers() {
  markersLayer.clearLayers();
  routeLayer.clearLayers();
  startPoint = null;
  endPoint = null;
  updateRouteSummary(null);
  updateCostChart(null);
}

async function doSearch() {
  const q = document.getElementById('search-input').value.trim();
  const category = document.getElementById('category-select').value;
  if (!q) return;
  setWeather(null);
  routeLayer.clearLayers();

  const url = `/api/search?q=${encodeURIComponent(q)}&category=${encodeURIComponent(category)}`;
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) {
    alert(data.error || 'Search failed');
    return;
  }
  const { geo, places, weather } = data;
  map.setView([geo.lat, geo.lon], 12);
  renderPlaces(places);
  setWeather(weather);
}

function renderPlaces(places) {
  markersLayer.clearLayers();
  const container = document.getElementById('places');
  container.innerHTML = '';
  if (!places || places.length === 0) {
    container.innerHTML = '<div class="text-muted">No places found for this category.</div>';
    return;
  }
  places.forEach((p) => {
    const col = document.createElement('div');
    col.className = 'col-md-6';
    const distanceKm = p.distance ? (p.distance/1000).toFixed(1) : '–';
    col.innerHTML = `
      <div class="card place-card h-100">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start">
            <h6 class="fw-bold mb-1">${p.name || 'Unknown'}</h6>
            <span class="badge bg-light text-dark">${distanceKm} km</span>
          </div>
          <div class="small text-muted mb-2">${p.address || ''}</div>
          <div class="d-flex gap-2 flex-wrap mb-2">
            ${(p.categories||[]).slice(0,3).map(c=>`<span class="badge bg-primary-subtle text-primary">${c}</span>`).join('')}
          </div>
          <div class="d-flex gap-2">
            <button class="btn btn-sm btn-outline-primary" data-action="focus" data-lat="${p.lat}" data-lon="${p.lon}">View on Map</button>
            <button class="btn btn-sm btn-outline-success" data-action="route" data-lat="${p.lat}" data-lon="${p.lon}">Set As Dest</button>
            <button class="btn btn-sm btn-outline-warning" data-action="bookmark" data-name="${encodeURIComponent(p.name)}" data-lat="${p.lat}" data-lon="${p.lon}">Bookmark</button>
          </div>
        </div>
      </div>`;
    container.appendChild(col);

    if (p.lat && p.lon) {
      const m = L.marker([p.lat, p.lon]).addTo(markersLayer);
      m.bindPopup(`<b>${p.name || ''}</b><br>${p.address || ''}`);
    }
  });

  container.onclick = async (e) => {
    const btn = e.target.closest('button');
    if (!btn) return;
    const action = btn.getAttribute('data-action');
    const lat = parseFloat(btn.getAttribute('data-lat'));
    const lon = parseFloat(btn.getAttribute('data-lon'));
    if (action === 'focus') {
      map.setView([lat, lon], 15);
    } else if (action === 'route') {
      if (!startPoint) startPoint = map.getCenter();
      endPoint = L.latLng(lat, lon);
      L.marker(endPoint).addTo(markersLayer);
    } else if (action === 'bookmark') {
      const name = decodeURIComponent(btn.getAttribute('data-name'));
      await addBookmark({ name, lat, lon });
    }
  };
}

function setWeather(data) {
  const el = document.getElementById('weather-current');
  if (!data || !data.current) {
    el.textContent = 'Weather unavailable.';
    updateWeatherChart(null);
    return;
  }
  const cur = data.current;
  el.innerHTML = `${cur.name} • ${Math.round(cur.main.temp)}°C • ${cur.weather?.[0]?.description || ''}`;

  const forecast = data.forecast?.list || [];
  const labels = forecast.map(x => x.dt_txt.slice(5,16));
  const temps = forecast.map(x => x.main.temp);
  updateWeatherChart({ labels, temps });
}

function updateWeatherChart(series) {
  const ctx = document.getElementById('weather-chart');
  if (weatherChart) weatherChart.destroy();
  if (!series) return;
  weatherChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: series.labels,
      datasets: [{ label: 'Temp (°C)', data: series.temps, borderColor: '#0d6efd', backgroundColor: 'rgba(13,110,253,.15)', tension: .25, fill: true }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: { x: { display: false } }
    }
  });
}

function updateRouteSummary(data) {
  const el = document.getElementById('route-summary');
  if (!data) { el.textContent = ''; return; }
  el.innerHTML = `Distance: <b>${data.distance_km} km</b> • Duration: <b>${data.duration_min} min</b>`;
}

function updateCostChart(breakdown) {
  const ctx = document.getElementById('cost-chart');
  if (costChart) costChart.destroy();
  if (!breakdown) return;
  const labels = Object.keys(breakdown);
  const values = Object.values(breakdown);
  costChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels, datasets: [{ data: values, backgroundColor: ['#198754','#0d6efd','#ffc107','#dc3545','#6f42c1'] }]
    },
    options: { plugins: { legend: { position: 'bottom' } } }
  });
}

async function estimateCost() {
  if (!startPoint || !endPoint) {
    alert('Pick start and end by clicking on the map or choosing a place.');
    return;
  }
  const mode = document.getElementById('mode').value;
  const res = await fetch('/api/route', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ start: { lat: startPoint.lat, lon: startPoint.lng }, end: { lat: endPoint.lat, lon: endPoint.lng }, mode })
  });
  const data = await res.json();
  if (!res.ok) { alert(data.error || 'Routing failed'); return; }
  routeLayer.clearLayers();
  routeLayer.addData(data.geometry);
  updateRouteSummary(data);
  updateCostChart(data.cost_breakdown);
}

async function refreshCurrency() {
  const base = document.getElementById('currency-base').value.trim() || 'USD';
  const res = await fetch(`/api/currency?base=${encodeURIComponent(base)}`);
  const data = await res.json();
  const el = document.getElementById('currency-list');
  if (!res.ok) { el.textContent = data.error || 'Currency unavailable'; return; }
  const rates = data.conversion_rates || data.rates || {};
  const top = ['EUR','GBP','JPY','AUD','CAD','INR','CNY'];
  el.innerHTML = top.map(k => `<span class="badge bg-light text-dark me-1 mb-1">${k}: ${Number(rates[k]).toFixed(2)}</span>`).join('');
}

async function loadBookmarks() {
  const res = await fetch('/api/bookmarks');
  const data = await res.json();
  const ul = document.getElementById('bookmarks');
  ul.innerHTML = '';
  data.forEach(item => {
    const li = document.createElement('li');
    li.className = 'list-group-item d-flex justify-content-between align-items-center';
    li.innerHTML = `
      <div>
        <div class="fw-semibold">${item.name}</div>
        <div class="small text-muted">${item.city || ''} ${item.country || ''}</div>
      </div>
      <div class="btn-group btn-group-sm">
        <button class="btn btn-outline-primary" data-action="go" data-lat="${item.lat}" data-lon="${item.lon}">Go</button>
        <button class="btn btn-outline-danger" data-action="del" data-id="${item.id}">Delete</button>
      </div>`;
    ul.appendChild(li);
  });
  ul.onclick = async (e) => {
    const btn = e.target.closest('button');
    if (!btn) return;
    const action = btn.getAttribute('data-action');
    if (action === 'go') {
      const lat = parseFloat(btn.getAttribute('data-lat'));
      const lon = parseFloat(btn.getAttribute('data-lon'));
      map.setView([lat, lon], 14);
    } else if (action === 'del') {
      const id = btn.getAttribute('data-id');
      const res = await fetch(`/api/bookmarks/${id}`, { method: 'DELETE' });
      if (res.ok) loadBookmarks();
    }
  };
}

async function addBookmark(payload) {
  await fetch('/api/bookmarks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
  loadBookmarks();
}

function bindUI() {
  document.getElementById('search-btn').onclick = doSearch;
  document.getElementById('estimate-btn').onclick = estimateCost;
  document.getElementById('clear-route').onclick = clearRouteAndTempMarkers;
  document.getElementById('currency-refresh').onclick = refreshCurrency;
  document.getElementById('refresh-bookmarks').onclick = loadBookmarks;
}

window.addEventListener('DOMContentLoaded', () => {
  initMap();
  bindUI();
  refreshCurrency();
  loadBookmarks();
});