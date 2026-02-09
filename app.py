"""
PhotoMap Flask Application
Serves photo metadata, thumbnails, and original images for the interactive map
"""
from flask import Flask, jsonify, send_file, send_from_directory, abort
import os
from threading import Thread
import time

from config import (
    HOST, PORT, DEBUG, PHOTO_DIRECTORY, THUMBNAIL_DIR, 
    THUMBNAIL_SIZE, THUMBNAIL_QUALITY, SUPPORTED_EXTENSIONS
)
from photo_scanner import scan_directory
from thumbnail_generator import generate_thumbnail, get_thumbnail_path

app = Flask(__name__, static_folder='static', static_url_path='/static')

# Global photo database (in-memory)
photo_database = []
scanning_in_progress = False


def initialize_photo_database():
    """
    Scan photo directory and populate the database.
    """
    global photo_database, scanning_in_progress
    
    scanning_in_progress = True
    print("Starting photo scan...")
    
    try:
        photos = scan_directory(PHOTO_DIRECTORY, SUPPORTED_EXTENSIONS)
        
        # Generate thumbnails for all photos
        print("Generating thumbnails...")
        for photo in photos:
            thumbnail_path = generate_thumbnail(
                photo['path'],
                photo['id'],
                THUMBNAIL_DIR,
                THUMBNAIL_SIZE,
                THUMBNAIL_QUALITY
            )
            
            if thumbnail_path:
                photo['has_thumbnail'] = True
            else:
                photo['has_thumbnail'] = False
        
        photo_database = photos
        print(f"Database initialized with {len(photo_database)} photos")
    except Exception as e:
        print(f"Error initializing photo database: {e}")
    finally:
        scanning_in_progress = False


@app.route('/')
def index():
    """
    Serve the main HTML page.
    """
    return send_file('templates/index.html')


@app.route('/api/photos')
def get_photos():
    """
    API endpoint to get all photos with GPS metadata.
    
    Returns:
        JSON array of photo objects with id, latitude, longitude, 
        thumbnail URL, full image URL, and timestamp
    """
    if scanning_in_progress:
        return jsonify({
            'status': 'scanning',
            'message': 'Photo scan in progress',
            'photos': []
        }), 202
    
    # Transform photo data for frontend
    photos_json = []
    for photo in photo_database:
        if photo.get('has_thumbnail'):
            photos_json.append({
                'id': photo['id'],
                'latitude': photo['latitude'],
                'longitude': photo['longitude'],
                'thumbnail': f"/api/thumbnail/{photo['id']}",
                'image': f"/api/image/{photo['id']}",
                'filename': photo['filename'],
                'timestamp': photo.get('timestamp')
            })
    
    return jsonify({
        'status': 'ready',
        'count': len(photos_json),
        'photos': photos_json
    })


@app.route('/api/thumbnail/<photo_id>')
def get_thumbnail(photo_id):
    """
    Serve a cached thumbnail image.
    
    Args:
        photo_id: Unique photo identifier
        
    Returns:
        JPEG thumbnail image
    """
    thumbnail_path = get_thumbnail_path(photo_id, THUMBNAIL_DIR)
    
    if os.path.exists(thumbnail_path):
        return send_file(thumbnail_path, mimetype='image/jpeg')
    else:
        abort(404)


@app.route('/api/image/<photo_id>')
def get_image(photo_id):
    """
    Serve the original full-resolution image.
    
    Args:
        photo_id: Unique photo identifier
        
    Returns:
        Original image file
    """
    # Find photo in database
    photo = next((p for p in photo_database if p['id'] == photo_id), None)
    
    if photo and os.path.exists(photo['path']):
        return send_file(photo['path'])
    else:
        abort(404)


@app.route('/api/status')
def get_status():
    """
    Get the status of the application.
    
    Returns:
        JSON with scanning status and photo count
    """
    return jsonify({
        'scanning': scanning_in_progress,
        'photo_count': len(photo_database),
        'photo_directory': PHOTO_DIRECTORY
    })


@app.route('/api/rescan', methods=['POST'])
def rescan():
    """
    Trigger a rescan of the photo directory.
    
    Returns:
        JSON status message
    """
    global scanning_in_progress
    
    if scanning_in_progress:
        return jsonify({
            'status': 'error',
            'message': 'Scan already in progress'
        }), 409
    
    # Start scan in background thread
    thread = Thread(target=initialize_photo_database)
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'status': 'started',
        'message': 'Photo rescan initiated'
    })


def main():
    """
    Main entry point for the application.
    """
    print("=" * 60)
    print("PhotoMap - Personal Photo Library Map Explorer")
    print("=" * 60)
    print(f"Photo directory: {PHOTO_DIRECTORY}")
    print(f"Thumbnail cache: {THUMBNAIL_DIR}")
    print("-" * 60)
    
    # Check if photo directory exists
    if not os.path.exists(PHOTO_DIRECTORY):
        print(f"WARNING: Photo directory does not exist: {PHOTO_DIRECTORY}")
        print("Please update PHOTO_DIRECTORY in config.py")
        print("-" * 60)
    
    # Initialize photo database in background
    thread = Thread(target=initialize_photo_database)
    thread.daemon = True
    thread.start()
    
    # Start Flask server
    print(f"Starting server at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    app.run(host=HOST, port=PORT, debug=DEBUG, threaded=True)


if __name__ == '__main__':
    main()
