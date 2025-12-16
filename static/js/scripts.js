/*!
    * Start Bootstrap - SB Admin v7.0.7 (https://startbootstrap.com/template/sb-admin)
    * Copyright 2013-2023 Start Bootstrap
    * Licensed under MIT (https://github.com/StartBootstrap/startbootstrap-sb-admin/blob/master/LICENSE)
    */
    // 
// Scripts
// 

window.addEventListener('DOMContentLoaded', event => {

    // Toggle the side navigation
    const sidebarToggle = document.body.querySelector('#sidebarToggle');
    if (sidebarToggle) {
        // Uncomment Below to persist sidebar toggle between refreshes
        // if (localStorage.getItem('sb|sidebar-toggle') === 'true') {
        //     document.body.classList.toggle('sb-sidenav-toggled');
        // }
        sidebarToggle.addEventListener('click', event => {
            event.preventDefault();
            document.body.classList.toggle('sb-sidenav-toggled');
            localStorage.setItem('sb|sidebar-toggle', document.body.classList.contains('sb-sidenav-toggled'));
        });
    }

    // Function to initialize dynamic map
    function initMap(startLat, startLng, endLat, endLng, route) {
        const map = L.map('map').setView([startLat, startLng], 12);

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        }).addTo(map);

        // Markers for start and end points
        L.marker([startLat, startLng]).addTo(map).bindPopup('Start Location').openPopup();
        L.marker([endLat, endLng]).addTo(map).bindPopup('End Location');

        // Plot route & Add waypoints if available
        if (route && route.length) {
            const routeCoordinates = route.map(point => [point.lat, point.lng]);

            // Draw route polyline
            const routeLine = L.polyline(routeCoordinates, { color: '#4285F4', weight: 4 }).addTo(map);
            map.fitBounds(routeLine.getBounds());

            // Add markers for each waypoint
            route.forEach((point, index) => {
                let markerText = `Waypoint ${index + 1}`;
                L.marker([point.lat, point.lng]).addTo(map).bindPopup(markerText);
            });
        }
    }

    // Initialize static map (Mumbai) if no dynamic data is provided
    const mapContainer = document.getElementById('map');
    if (mapContainer) {
        if (window.tripData) {
            // Dynamic trip data from the backend
            const { startLat, startLng, endLat, endLng, route } = window.tripData;
            initMap(startLat, startLng, endLat, endLng, route);
        } else {
            // Static fallback map (Mumbai)
            const map = L.map('map').setView([19.0760, 72.8777], 13);

            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            }).addTo(map);

            L.marker([19.0760, 72.8777]).addTo(map)
                .bindPopup('Vehicle Location: Mumbai')
                .openPopup();
        }
    }
});

