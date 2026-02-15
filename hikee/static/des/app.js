// hikee/static/hikee/app.js
const Hikee = {
  map: null,
  track: [],
  marker: null,

  initMap: function (elementId, options = {}) {
    this.map = L.map(elementId).setView([43.238949, 76.889709], options.zoom || 12); // Алматы по умолчанию
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(this.map);
  },

  updateTrack: function (lat, lon, acc) {
    if (!this.map) return;
    const latlng = [lat, lon];
    this.track.push(latlng);
    if (!this.marker) {
      this.marker = L.marker(latlng).addTo(this.map);
    } else {
      this.marker.setLatLng(latlng);
    }
    L.circle(latlng, { radius: acc, color: 'blue', fillOpacity: 0.1 }).addTo(this.map);
  },

  centerTrack: function () {
    if (this.marker && this.map) {
      this.map.setView(this.marker.getLatLng(), 13);
    }
  }
};
