"""
Photo Scanner - Recursively scan directory and extract GPS metadata from images
"""
import os
import exifread
from datetime import datetime
from typing import Optional, Dict, List, Tuple
import hashlib


def convert_to_degrees(value) -> float:
    """
    Convert GPS coordinates from degrees/minutes/seconds to decimal degrees.
    
    Args:
        value: EXIF GPS coordinate value
        
    Returns:
        Decimal degree coordinate
    """
    d = float(value.values[0].num) / float(value.values[0].den)
    m = float(value.values[1].num) / float(value.values[1].den)
    s = float(value.values[2].num) / float(value.values[2].den)
    
    return d + (m / 60.0) + (s / 3600.0)


def get_gps_coordinates(tags: Dict) -> Optional[Tuple[float, float]]:
    """
    Extract GPS latitude and longitude from EXIF tags.
    
    Args:
        tags: Dictionary of EXIF tags
        
    Returns:
        Tuple of (latitude, longitude) or None if GPS data not found
    """
    try:
        # Get GPS latitude
        gps_latitude = tags.get('GPS GPSLatitude')
        gps_latitude_ref = tags.get('GPS GPSLatitudeRef')
        
        # Get GPS longitude
        gps_longitude = tags.get('GPS GPSLongitude')
        gps_longitude_ref = tags.get('GPS GPSLongitudeRef')
        
        if not all([gps_latitude, gps_latitude_ref, gps_longitude, gps_longitude_ref]):
            return None
        
        # Convert to decimal degrees
        lat = convert_to_degrees(gps_latitude)
        lon = convert_to_degrees(gps_longitude)
        
        # Apply direction (South and West are negative)
        if gps_latitude_ref.values[0] != 'N':
            lat = -lat
        if gps_longitude_ref.values[0] != 'E':
            lon = -lon
        
        return (lat, lon)
    except (KeyError, AttributeError, ValueError, ZeroDivisionError) as e:
        return None


def get_datetime(tags: Dict) -> Optional[str]:
    """
    Extract datetime from EXIF tags.
    
    Args:
        tags: Dictionary of EXIF tags
        
    Returns:
        ISO format datetime string or None
    """
    try:
        # Try different datetime tags
        for tag_name in ['EXIF DateTimeOriginal', 'EXIF DateTimeDigitized', 'Image DateTime']:
            if tag_name in tags:
                dt_str = str(tags[tag_name])
                # EXIF datetime format: "YYYY:MM:DD HH:MM:SS"
                dt = datetime.strptime(dt_str, '%Y:%m:%d %H:%M:%S')
                return dt.isoformat()
        return None
    except (ValueError, AttributeError) as e:
        return None


def generate_photo_id(file_path: str) -> str:
    """
    Generate a unique ID for a photo based on its file path.
    
    Args:
        file_path: Full path to the photo file
        
    Returns:
        MD5 hash of the file path
    """
    return hashlib.md5(file_path.encode()).hexdigest()


def scan_photo(file_path: str) -> Optional[Dict]:
    """
    Scan a single photo file and extract GPS metadata.
    
    Args:
        file_path: Full path to the image file
        
    Returns:
        Dictionary with photo metadata or None if no GPS data
    """
    try:
        with open(file_path, 'rb') as f:
            tags = exifread.process_file(f, details=False)
            
        # Extract GPS coordinates
        coordinates = get_gps_coordinates(tags)
        if not coordinates:
            return None
        
        latitude, longitude = coordinates
        
        # Extract datetime
        timestamp = get_datetime(tags)
        
        # Get file info
        filename = os.path.basename(file_path)
        photo_id = generate_photo_id(file_path)
        
        return {
            'id': photo_id,
            'path': file_path,
            'filename': filename,
            'latitude': latitude,
            'longitude': longitude,
            'timestamp': timestamp
        }
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None


def scan_directory(directory: str, supported_extensions: set) -> List[Dict]:
    """
    Recursively scan directory for images with GPS metadata.
    
    Args:
        directory: Root directory to scan
        supported_extensions: Set of supported file extensions (lowercase)
        
    Returns:
        List of photo metadata dictionaries
    """
    photos = []
    
    print(f"Scanning directory: {directory}")
    
    for root, dirs, files in os.walk(directory):
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            
            if ext in supported_extensions:
                file_path = os.path.join(root, filename)
                photo_data = scan_photo(file_path)
                
                if photo_data:
                    photos.append(photo_data)
                    print(f"Found photo with GPS: {filename}")
    
    print(f"Total photos with GPS data: {len(photos)}")
    return photos


if __name__ == "__main__":
    # Test scanning
    from config import PHOTO_DIRECTORY, SUPPORTED_EXTENSIONS
    
    photos = scan_directory(PHOTO_DIRECTORY, SUPPORTED_EXTENSIONS)
    
    if photos:
        print("\nSample photo data:")
        print(photos[0])
    else:
        print("\nNo photos with GPS data found.")
