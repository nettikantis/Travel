/* global L, Chart */
(function () {
	const mapEl = document.getElementById('map');
	let map, userMarker, placesLayer;
	let selectedPlace = null;

	function initMap() {
		if (!mapEl) return;
		const lat = parseFloat(mapEl.dataset.lat);
		const lon = parseFloat(mapEl.dataset.lon);
		map = L.map('map').setView([lat, lon], 13);
		L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
			maxZoom: 19,
			attribution: '&copy; OpenStreetMap contributors'
		}).addTo(map);
		userMarker = L.marker([lat, lon]).addTo(map).bindPopup('Center');
		placesLayer = L.layerGroup().addTo(map);
		refreshPlaceMarkers();
	}

	function refreshPlaceMarkers() {
		placesLayer.clearLayers();
		document.querySelectorAll('.place-card').forEach(card => {
			const plat = parseFloat(card.dataset.lat);
			const plon = parseFloat(card.dataset.lon);
			const pname = card.dataset.name;
			const paddr = card.dataset.address || '';
			const marker = L.marker([plat, plon]).addTo(placesLayer).bindPopup(`<b>${pname}</b><br>${paddr}`);
			marker.on('click', () => (selectedPlace = { lat: plat, lon: plon, name: pname, address: paddr }));
		});
	}

	function bindPlaceFilters() {
		document.querySelectorAll('.filter-type').forEach(btn => {
			btn.addEventListener('click', async () => {
				const lat = parseFloat(document.getElementById('placesGrid').dataset.lat);
				const lon = parseFloat(document.getElementById('placesGrid').dataset.lon);
				const type = btn.dataset.type;
				const res = await fetch(`/api/places?lat=${lat}&lon=${lon}&type=${type}`);
				const data = await res.json();
				const grid = document.getElementById('placesGrid');
				grid.innerHTML = '';
				data.slice(0, 12).forEach(p => {
					const col = document.createElement('div');
					col.className = 'col';
					col.innerHTML = `
						<div class="card h-100 place-card" data-lat="${p.latitude}" data-lon="${p.longitude}" data-name="${p.name}" data-address="${p.address || ''}">
							<div class="card-body">
								<h6 class="card-title">${p.name}</h6>
								<p class="card-text small text-muted">${p.address || ''}</p>
								<div class="d-flex gap-2">
									<button class="btn btn-sm btn-outline-secondary btn-route" data-mode="walking">Route</button>
									<button class="btn btn-sm btn-outline-success btn-bookmark">Save</button>
								</div>
							</div>
						</div>`;
					grid.appendChild(col);
				});
				refreshPlaceMarkers();
				bindDynamicButtons();
			});
		});
	}

	async function computeRoute(mode, cpkOverride) {
		if (!selectedPlace) return;
		const center = userMarker.getLatLng();
		const url = `/api/route?start_lat=${center.lat}&start_lon=${center.lng}&end_lat=${selectedPlace.lat}&end_lon=${selectedPlace.lon}&mode=${mode}`;
		const res = await fetch(url);
		const data = await res.json();
		const distanceKm = data.distance_km || 0;
		const cost = data.cost || { estimated_cost: 0 };
		if (cpkOverride) {
			const newTotal = Math.round(distanceKm * parseFloat(cpkOverride) * 100) / 100;
			cost.cost_per_km = parseFloat(cpkOverride);
			cost.estimated_cost = newTotal;
		}
		updateCostChart(distanceKm, cost);
	}

	let costChart;
	function updateCostChart(distanceKm, cost) {
		const ctx = document.getElementById('costChart');
		if (!ctx) return;
		const labels = ['Distance (km)', 'Cost ($)'];
		const vals = [distanceKm, cost.estimated_cost || 0];
		if (costChart) {
			costChart.data.labels = labels;
			costChart.data.datasets[0].data = vals;
			costChart.update();
			return;
		}
		costChart = new Chart(ctx, {
			type: 'bar',
			data: { labels, datasets: [{ label: 'Trip', data: vals, backgroundColor: ['#0d6efd88', '#19875488'] }] },
			options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }
		});
	}

	function bindRouteButtons() {
		document.addEventListener('click', (e) => {
			const btn = e.target.closest('.btn-route');
			if (!btn) return;
			const mode = btn.dataset.mode || 'walking';
			computeRoute(mode);
		});
	}

	function bindCostForm() {
		const form = document.getElementById('costForm');
		if (!form) return;
		form.addEventListener('submit', (e) => {
			e.preventDefault();
			const mode = form.elements['mode'].value;
			const cpk = form.elements['cpk'].value;
			computeRoute(mode, cpk);
		});
	}

	function initForecastChart() {
		const canvas = document.getElementById('forecastChart');
		if (!canvas) return;
		const data = JSON.parse(canvas.dataset.forecast || '[]');
		const labels = data.map(d => d.date.slice(5));
		const temps = data.map(d => d.avg_temp);
		new Chart(canvas, {
			type: 'line',
			data: { labels, datasets: [{ label: 'Avg Temp (°C)', data: temps, borderColor: '#0d6efd', backgroundColor: '#0d6efd22' }] },
			options: { scales: { y: { beginAtZero: false } } }
		});
	}

	async function loadBookmarks() {
		const list = document.getElementById('bookmarksList');
		if (!list) return;
		const res = await fetch('/api/bookmarks');
		const items = await res.json();
		list.innerHTML = '';
		items.forEach(b => {
			const li = document.createElement('li');
			li.className = 'list-group-item d-flex justify-content-between align-items-center';
			li.innerHTML = `<span>${b.name} <span class="text-muted">(${b.city || ''})</span></span><button class="btn btn-sm btn-outline-danger" data-del="${b.id}">Delete</button>`;
			list.appendChild(li);
		});
		list.addEventListener('click', async (e) => {
			const del = e.target.closest('button[data-del]');
			if (!del) return;
			const id = del.dataset.del;
			await fetch(`/api/bookmarks/${id}`, { method: 'DELETE' });
			await loadBookmarks();
		});
	}

	function bindDynamicButtons() {
		document.querySelectorAll('.btn-bookmark').forEach(btn => {
			btn.addEventListener('click', async (e) => {
				const card = e.target.closest('.place-card');
				const name = card.dataset.name;
				const address = card.dataset.address || '';
				const lat = parseFloat(card.dataset.lat);
				const lon = parseFloat(card.dataset.lon);
				await fetch('/api/bookmarks', {
					method: 'POST',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify({ name, address, latitude: lat, longitude: lon, category: 'place' })
				});
				await loadBookmarks();
			});
		});
	}

	function bindCurrencyForm() {
		const form = document.getElementById('currencyForm');
		const result = document.getElementById('currencyResult');
		if (!form) return;
		form.addEventListener('submit', async (e) => {
			e.preventDefault();
			const amount = form.elements['amount'].value;
			const from = form.elements['from'].value;
			const to = form.elements['to'].value;
			const res = await fetch(`/api/currency?amount=${amount}&from=${from}&to=${to}`);
			const data = await res.json();
			if (data && data.result != null) {
				result.textContent = `${amount} ${from.toUpperCase()} = ${data.result.toFixed(2)} ${to.toUpperCase()}`;
			} else {
				result.textContent = 'Conversion failed';
			}
		});
	}

	document.addEventListener('DOMContentLoaded', () => {
		initMap();
		bindPlaceFilters();
		bindRouteButtons();
		bindCostForm();
		initForecastChart();
		bindDynamicButtons();
		bindCurrencyForm();
		loadBookmarks();
	});
})();