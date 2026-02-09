// PhotoMap - Interactive Map JavaScript

// Global variables
let map;
let markerClusterGroup;
let photos = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeMap();
    loadPhotos();
    setupEventListeners();
});

/**
 * Initialize the Leaflet map
 */
function initializeMap() {
    // Create map centered on world view
    map = L.map('map', {
        center: [20, 0],
        zoom: 2,
        zoomControl: true,
        worldCopyJump: true
    });
    
    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19,
        minZoom: 2
    }).addTo(map);
    
    // Initialize marker cluster group with custom options
    markerClusterGroup = L.markerClusterGroup({
        spiderfyOnMaxZoom: true,
        showCoverageOnHover: false,
        zoomToBoundsOnClick: true,
        maxClusterRadius: 80,
        disableClusteringAtZoom: 18,
        animate: true,
        animateAddingMarkers: true,
        spiderfyDistanceMultiplier: 1.5,
        iconCreateFunction: function(cluster) {
            // Sum up total photo count from all markers in cluster
            let totalPhotos = 0;
            cluster.getAllChildMarkers().forEach(marker => {
                totalPhotos += marker.options.photoCount || 1;
            });
            
            let size = 'small';
            if (totalPhotos >= 100) {
                size = 'large';
            } else if (totalPhotos >= 10) {
                size = 'medium';
            }
            
            return L.divIcon({
                html: '<div><span>' + totalPhotos + '</span></div>',
                className: 'marker-cluster marker-cluster-' + size,
                iconSize: L.point(40, 40)
            });
        }
    });
    
    map.addLayer(markerClusterGroup);
}

/**
 * Load photos from the API
 */
async function loadPhotos() {
    showLoading(true);
    
    try {
        const response = await fetch('/api/photos');
        const data = await response.json();
        
        if (data.status === 'scanning') {
            updatePhotoCount('Scanning photos...');
            // Retry after 2 seconds
            setTimeout(loadPhotos, 2000);
            return;
        }
        
        photos = data.photos;
        updatePhotoCount(`${photos.length} photos with GPS data`);
        
        if (photos.length > 0) {
            addMarkersToMap(photos);
            fitMapToMarkers();
        } else {
            updatePhotoCount('No photos with GPS data found');
        }
        
        showLoading(false);
    } catch (error) {
        console.error('Error loading photos:', error);
        updatePhotoCount('Error loading photos');
        showLoading(false);
    }
}

/**
 * Group photos by location
 */
function groupPhotosByLocation(photos) {
    const locationMap = new Map();
    
    photos.forEach(photo => {
        // Create a key from coordinates (rounded to 6 decimal places)
        const lat = photo.latitude.toFixed(6);
        const lng = photo.longitude.toFixed(6);
        const key = `${lat},${lng}`;
        
        if (!locationMap.has(key)) {
            locationMap.set(key, []);
        }
        locationMap.get(key).push(photo);
    });
    
    return locationMap;
}

/**
 * Add photo markers to the map with clustering
 */
function addMarkersToMap(photos) {
    // Clear existing markers
    markerClusterGroup.clearLayers();
    
    // Group photos by location
    const locationGroups = groupPhotosByLocation(photos);
    
    locationGroups.forEach((photosAtLocation, locationKey) => {
        const firstPhoto = photosAtLocation[0];
        
        // Create marker at photo location
        const marker = L.marker([firstPhoto.latitude, firstPhoto.longitude], {
            icon: L.icon({
                iconUrl: firstPhoto.thumbnail,
                iconSize: [40, 40],
                iconAnchor: [20, 20],
                popupAnchor: [0, -20],
                className: 'photo-marker'
            }),
            photoCount: photosAtLocation.length  // Store photo count for clustering
        });
        
        // Create popup content for single photo or gallery
        let popupContent;
        if (photosAtLocation.length === 1) {
            popupContent = createPopupContent(firstPhoto);
        } else {
            popupContent = createGalleryPopupContent(photosAtLocation);
        }
        
        marker.bindPopup(popupContent, {
            maxWidth: photosAtLocation.length > 1 ? 400 : 250,
            minWidth: photosAtLocation.length > 1 ? 350 : 220
        });
        
        // Add marker to cluster group
        markerClusterGroup.addLayer(marker);
    });
}

/**
 * Create popup content for a photo
 */
function createPopupContent(photo) {
    const div = document.createElement('div');
    div.className = 'photo-popup';
    
    // Thumbnail image
    const img = document.createElement('img');
    img.src = photo.thumbnail;
    img.alt = photo.filename;
    img.onclick = () => openImageModal(photo);
    div.appendChild(img);
    
    // Filename
    const filename = document.createElement('div');
    filename.className = 'filename';
    filename.textContent = photo.filename;
    div.appendChild(filename);
    
    // Timestamp
    if (photo.timestamp) {
        const timestamp = document.createElement('div');
        timestamp.className = 'timestamp';
        const date = new Date(photo.timestamp);
        timestamp.textContent = formatDate(date);
        div.appendChild(timestamp);
    }
    
    return div;
}

/**
 * Create gallery popup content for multiple photos at same location
 */
function createGalleryPopupContent(photos) {
    const div = document.createElement('div');
    div.className = 'photo-gallery-popup';
    
    // Header
    const header = document.createElement('div');
    header.className = 'gallery-header';
    header.textContent = `${photos.length} photos at this location`;
    div.appendChild(header);
    
    // Gallery container
    const gallery = document.createElement('div');
    gallery.className = 'gallery-grid';
    
    photos.forEach(photo => {
        const photoItem = document.createElement('div');
        photoItem.className = 'gallery-item';
        
        // Thumbnail
        const img = document.createElement('img');
        img.src = photo.thumbnail;
        img.alt = photo.filename;
        img.onclick = () => openImageModal(photo);
        photoItem.appendChild(img);
        
        // Info overlay
        const info = document.createElement('div');
        info.className = 'gallery-item-info';
        info.textContent = photo.filename;
        photoItem.appendChild(info);
        
        gallery.appendChild(photoItem);
    });
    
    div.appendChild(gallery);
    
    return div;
}

/**
 * Fit map to show all markers
 */
function fitMapToMarkers() {
    if (markerClusterGroup.getLayers().length > 0) {
        const bounds = markerClusterGroup.getBounds();
        map.fitBounds(bounds, {
            padding: [50, 50],
            maxZoom: 15
        });
    }
}

/**
 * Open image modal with full resolution photo
 */
function openImageModal(photo) {
    const modal = document.getElementById('image-modal');
    const modalImage = document.getElementById('modal-image');
    const modalFilename = document.getElementById('modal-filename');
    const modalTimestamp = document.getElementById('modal-timestamp');
    
    modalImage.src = photo.image;
    modalFilename.textContent = photo.filename;
    
    if (photo.timestamp) {
        const date = new Date(photo.timestamp);
        modalTimestamp.textContent = formatDate(date);
    } else {
        modalTimestamp.textContent = '';
    }
    
    modal.classList.add('show');
}

/**
 * Close image modal
 */
function closeImageModal() {
    const modal = document.getElementById('image-modal');
    modal.classList.remove('show');
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Close modal button
    document.getElementById('modal-close').addEventListener('click', closeImageModal);
    
    // Close modal when clicking outside image
    document.getElementById('image-modal').addEventListener('click', function(e) {
        if (e.target === this) {
            closeImageModal();
        }
    });
    
    // Close modal with Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeImageModal();
        }
    });
    
    // Rescan button
    document.getElementById('rescan-btn').addEventListener('click', async function() {
        const button = this;
        button.disabled = true;
        button.textContent = 'Scanning...';
        
        try {
            const response = await fetch('/api/rescan', { method: 'POST' });
            if (response.ok) {
                updatePhotoCount('Rescanning...');
                setTimeout(() => {
                    loadPhotos();
                    button.disabled = false;
                    button.textContent = 'Rescan Photos';
                }, 2000);
            }
        } catch (error) {
            console.error('Error rescanning:', error);
            button.disabled = false;
            button.textContent = 'Rescan Photos';
        }
    });
}

/**
 * Show or hide loading overlay
 */
function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    if (show) {
        overlay.classList.remove('hidden');
    } else {
        overlay.classList.add('hidden');
    }
}

/**
 * Update photo count display
 */
function updatePhotoCount(text) {
    document.getElementById('photo-count').textContent = text;
}

/**
 * Format date for display
 */
function formatDate(date) {
    const options = {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return date.toLocaleDateString(undefined, options);
}

/**
 * Check application status periodically
 */
function checkStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            if (data.scanning && photos.length === 0) {
                updatePhotoCount('Scanning photos...');
                setTimeout(loadPhotos, 2000);
            }
        })
        .catch(error => console.error('Error checking status:', error));
}

// Check status every 5 seconds if no photos loaded
setInterval(() => {
    if (photos.length === 0) {
        checkStatus();
    }
}, 5000);
