"""
Configuration file for PhotoMap application
"""
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Directory containing photos to scan
# CHANGE THIS to your photo library location
PHOTO_DIRECTORY = os.path.expanduser("~/Pictures/sample_photos")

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

# Map settings
DEFAULT_MAP_CENTER = [20, 0]  # Latitude, Longitude
DEFAULT_ZOOM = 2
