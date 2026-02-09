# PhotoMap - Personal Photo Library Map Explorer

A self-hosted web application that lets you explore your personal photo library on an interactive world map based on GPS metadata embedded in your images. Built with Python (Flask), Leaflet.js, and OpenStreetMap, this application closely mimics the Google Photos map experience with smooth zooming and dynamic clustering.

![PhotoMap Screenshot](screenshot.png)

## Features

- 📍 **GPS-Based Photo Mapping** - Automatically extracts GPS coordinates from photo EXIF metadata
- 🗺️ **Interactive Map** - Smooth pan and zoom with OpenStreetMap tiles
- 🔍 **Dynamic Clustering** - Photos automatically group into clusters when zoomed out, progressively splitting as you zoom in
- 🖼️ **Thumbnail Generation** - Efficient cached thumbnails for fast loading
- 🔒 **Fully Self-Hosted** - All data stays on your local machine
- 💯 **Open Source** - Uses only free and open-source tools
- 📱 **Responsive Design** - Works on desktop and mobile devices
- ⚡ **Performance Optimized** - Lazy loading of full-resolution images
- 🌐 **Offline Capable** - Works without internet (except map tile loading)

## Technology Stack

**Backend:**
- Python 3.7+
- Flask - Web framework
- Pillow - Image processing and thumbnail generation
- exifread - EXIF metadata extraction
- piexif - Additional EXIF support

**Frontend:**
- Leaflet.js - Interactive map library
- Leaflet.markercluster - Client-side marker clustering
- OpenStreetMap - Free map tiles
- Vanilla JavaScript - No framework dependencies

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Photo library with GPS-tagged images

### Setup Steps

1. **Clone or download this repository:**
   ```bash
   cd /path/to/PhotoMap
   ```

2. **Create environment and install dependencies:**
   
   **Option A: Using Conda (Recommended if you have conda)**
   ```bash
   ./setup_conda.sh
   # Or manually:
   conda env create -f environment.yml
   conda activate photomap
   ```
   
   **Option B: Using venv**
   ```bash
   ./setup.sh
   # Or manually:
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure your photo directory:**
   
   Edit `config.py` and update the `PHOTO_DIRECTORY` variable to point to your photo library:
   ```python
   PHOTO_DIRECTORY = os.path.expanduser("~/Pictures")  # Change this path
   ```

4. **Run the application:**
   ```bash
   # Activate environment first (if not already activated)
   conda activate photomap  # For conda
   # OR
   source venv/bin/activate  # For venv
   
   # Then run the app
   python app.py
   ```

5. **Open in browser:**
   
   Navigate to `http://127.0.0.1:5000`

## Configuration

Edit `config.py` to customize the application:

```python
# Directory containing photos to scan
PHOTO_DIRECTORY = os.path.expanduser("~/Pictures")

# Directory for cached thumbnails
THUMBNAIL_DIR = os.path.join(BASE_DIR, "data", "thumbnails")

# Thumbnail settings
THUMBNAIL_SIZE = (300, 300)  # Max width, height
THUMBNAIL_QUALITY = 85  # JPEG quality (1-100)

# Supported image extensions
SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.heic'}

# Server settings
HOST = "127.0.0.1"
PORT = 5000
DEBUG = True
```

## Usage

### Initial Scan

When you first start the application, it will:
1. Recursively scan your configured photo directory
2. Extract GPS metadata from all supported image files
3. Generate and cache thumbnails for photos with GPS data
4. Display photos on the interactive map

### Navigating the Map

- **Zoom In/Out:** Mouse wheel, pinch gesture, or +/- buttons
- **Pan:** Click and drag the map
- **View Clusters:** Zoomed-out photos appear as numbered clusters
- **Expand Clusters:** Click a cluster or zoom in to see individual photos
- **View Photo Details:** Click a photo marker to see thumbnail, filename, and date

### Viewing Full Resolution Images

1. Click on a photo marker to open the popup
2. Click on the thumbnail in the popup
3. A modal will open displaying the full-resolution image
4. Close by clicking the X, clicking outside the image, or pressing Escape

### Rescanning Photos

If you add new photos to your library:
1. Click the "Rescan Photos" button in the info panel
2. The application will rescan your photo directory
3. New photos with GPS data will appear on the map

## Project Structure

```
PhotoMap/
├── app.py                      # Flask application and API endpoints
├── photo_scanner.py            # Photo scanning and EXIF extraction
├── thumbnail_generator.py      # Thumbnail generation and caching
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── templates/
│   └── index.html             # Main HTML page
├── static/
│   ├── css/
│   │   └── style.css          # Application styles
│   └── js/
│       └── map.js             # Map and clustering logic
├── data/
│   └── thumbnails/            # Cached thumbnail images (generated)
└── README.md                  # This file
```

## API Endpoints

### GET `/api/photos`
Returns JSON array of all photos with GPS metadata.

**Response:**
```json
{
  "status": "ready",
  "count": 42,
  "photos": [
    {
      "id": "abc123...",
      "latitude": 40.7128,
      "longitude": -74.0060,
      "thumbnail": "/api/thumbnail/abc123...",
      "image": "/api/image/abc123...",
      "filename": "IMG_1234.jpg",
      "timestamp": "2024-06-15T14:30:00"
    }
  ]
}
```

### GET `/api/thumbnail/<photo_id>`
Serves cached thumbnail image for a photo.

### GET `/api/image/<photo_id>`
Serves full-resolution original image.

### GET `/api/status`
Returns application status and photo count.

### POST `/api/rescan`
Triggers a rescan of the photo directory.

## GPS Coordinate Extraction

The application extracts GPS coordinates from EXIF metadata:

1. **Reads EXIF tags:** `GPS GPSLatitude`, `GPS GPSLongitude`, and reference tags
2. **Converts DMS to Decimal:** Degrees/Minutes/Seconds → Decimal degrees
3. **Applies Direction:** South and West coordinates are negative
4. **Validates Data:** Ignores photos without valid GPS coordinates

### Supported Image Formats

- `.jpg` / `.jpeg` - JPEG images (most common)
- `.png` - PNG images with EXIF
- `.heic` - HEIC/HEIF images (requires Pillow with HEIF support)

## Performance Optimization

- **Thumbnail Caching:** Thumbnails are generated once and cached on disk
- **Lazy Loading:** Full-resolution images load only when explicitly requested
- **Client-Side Clustering:** Leaflet.markercluster handles grouping in the browser
- **Efficient Scanning:** Photos without GPS data are ignored during processing

## Troubleshooting

### No photos appearing on the map

1. **Check photo directory:** Ensure `PHOTO_DIRECTORY` in `config.py` is correct
2. **Verify GPS data:** Not all photos have GPS metadata (check camera/phone settings)
3. **Check console:** Look for error messages in the terminal and browser console
4. **Supported formats:** Ensure images are in supported formats (.jpg, .jpeg, .png, .heic)

### Application not starting

1. **Check dependencies:** Run `pip install -r requirements.txt`
2. **Python version:** Ensure Python 3.7+ is installed
3. **Port conflict:** Change `PORT` in `config.py` if 5000 is in use
4. **Permissions:** Ensure read access to photo directory and write access to thumbnail cache

### Slow performance

1. **Large photo library:** Initial scan may take time for thousands of photos
2. **Thumbnail cache:** Thumbnails are generated once; subsequent loads are faster
3. **Reduce thumbnail size:** Adjust `THUMBNAIL_SIZE` in `config.py`
4. **Clear cache:** Delete contents of `data/thumbnails/` to regenerate thumbs

### HEIC images not working

Install Pillow with HEIF support:
```bash
pip install pillow-heif
```

## Privacy and Security

- **Local Only:** All data stays on your machine; nothing is sent to external servers
- **No Tracking:** No analytics or telemetry
- **Map Tiles:** OpenStreetMap tiles are loaded from public servers (can be cached locally)
- **No Database:** Photo metadata is stored in memory; original files are never modified

## Contributing

This is a personal project, but suggestions and improvements are welcome! Feel free to fork and customize for your needs.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- **Leaflet.js** - Amazing open-source mapping library
- **OpenStreetMap** - Free and open map data
- **Leaflet.markercluster** - Efficient marker clustering
- **Flask** - Lightweight Python web framework
- **Pillow** - Python image processing

## Future Enhancements

Potential features for future versions:

- [ ] Photo filtering by date range
- [ ] Search functionality
- [ ] Heatmap view
- [ ] Photo editing and tagging
- [ ] Export photo locations to KML/GPX
- [ ] Local map tile caching for full offline support
- [ ] Multiple photo library support
- [ ] Photo upload and GPS tagging for images without location data

## Support

For issues, questions, or suggestions, please check:
1. This README for troubleshooting steps
2. Console logs for error messages
3. Configuration in `config.py`

---

**Enjoy exploring your photo memories on the map! 📸🗺️**
