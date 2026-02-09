"""
Thumbnail Generator - Generate and cache image thumbnails
"""
import os
from PIL import Image
from typing import Optional
import hashlib


def get_thumbnail_path(photo_id: str, thumbnail_dir: str) -> str:
    """
    Get the file path for a cached thumbnail.
    
    Args:
        photo_id: Unique ID of the photo
        thumbnail_dir: Directory where thumbnails are cached
        
    Returns:
        Full path to thumbnail file
    """
    return os.path.join(thumbnail_dir, f"{photo_id}.jpg")


def generate_thumbnail(image_path: str, photo_id: str, thumbnail_dir: str, 
                       size: tuple, quality: int = 85) -> Optional[str]:
    """
    Generate a thumbnail for an image and cache it.
    
    Args:
        image_path: Path to the original image
        photo_id: Unique ID for the photo
        thumbnail_dir: Directory to save thumbnails
        size: Maximum (width, height) for thumbnail
        quality: JPEG quality (1-100)
        
    Returns:
        Path to cached thumbnail or None if failed
    """
    thumbnail_path = get_thumbnail_path(photo_id, thumbnail_dir)
    
    # Return cached thumbnail if it exists
    if os.path.exists(thumbnail_path):
        return thumbnail_path
    
    try:
        # Open and process image
        with Image.open(image_path) as img:
            # Convert RGBA to RGB if necessary
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            elif img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            
            # Generate thumbnail maintaining aspect ratio
            img.thumbnail(size, Image.Resampling.LANCZOS)
            
            # Ensure thumbnail directory exists
            os.makedirs(thumbnail_dir, exist_ok=True)
            
            # Save thumbnail
            img.save(thumbnail_path, 'JPEG', quality=quality, optimize=True)
            
        return thumbnail_path
    except Exception as e:
        print(f"Error generating thumbnail for {image_path}: {e}")
        return None


def clear_thumbnail_cache(thumbnail_dir: str):
    """
    Clear all cached thumbnails.
    
    Args:
        thumbnail_dir: Directory containing cached thumbnails
    """
    if not os.path.exists(thumbnail_dir):
        return
    
    count = 0
    for filename in os.listdir(thumbnail_dir):
        file_path = os.path.join(thumbnail_dir, filename)
        if os.path.isfile(file_path) and filename.endswith('.jpg'):
            os.remove(file_path)
            count += 1
    
    print(f"Cleared {count} thumbnails from cache")


if __name__ == "__main__":
    # Test thumbnail generation
    from config import THUMBNAIL_DIR, THUMBNAIL_SIZE, THUMBNAIL_QUALITY
    
    # Example usage
    test_image = "/path/to/test/image.jpg"  # Replace with actual image path
    test_id = hashlib.md5(test_image.encode()).hexdigest()
    
    thumbnail = generate_thumbnail(
        test_image, 
        test_id, 
        THUMBNAIL_DIR, 
        THUMBNAIL_SIZE, 
        THUMBNAIL_QUALITY
    )
    
    if thumbnail:
        print(f"Thumbnail generated: {thumbnail}")
    else:
        print("Failed to generate thumbnail")
