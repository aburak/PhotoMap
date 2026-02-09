# PhotoMap - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies

**Option A: Using Conda (Recommended if you have conda)**
```bash
./setup_conda.sh

# Or manually
conda env create -f environment.yml
```

**Option B: Using venv**
```bash
./setup.sh

# Or manually
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure Photo Directory

Edit `config.py` and change the photo directory path:

```python
PHOTO_DIRECTORY = os.path.expanduser("~/Pictures")  # ← Change this!
```

### Step 3: Run the Application

```bash
# If using conda:
conda activate photomap
python app.py

# If using venv:
source venv/bin/activate  # On Windows: venv\Scripts\activate
python app.py
```

### Step 4: Open in Browser

Navigate to: http://127.0.0.1:5000

That's it! Your photos with GPS data will appear on the map.

---

## 📝 Key Points

- Photos **must have GPS metadata** (taken with location services enabled on your phone/camera)
- The first scan may take a few minutes for large photo libraries
- Thumbnails are generated once and cached for speed
- The map requires internet for tiles (OpenStreetMap), but everything else is local

## 🔧 Common Issues

**No photos showing up?**
- Check if your photos have GPS data (most phone photos do, many DSLR photos don't)
- Verify the PHOTO_DIRECTORY path is correct
- Look for error messages in the terminal

**Application won't start?**
- Ensure Python 3.7+ is installed: `python3 --version`
- Check if port 5000 is available (change PORT in config.py if needed)
- Make sure all dependencies installed: `pip install -r requirements.txt`

## 🎯 What to Expect

When you open the application:
1. Map loads with world view
2. Photo scanning starts in the background
3. Photos with GPS data appear as markers
4. Clusters show photo counts (click to zoom in)
5. Individual markers show thumbnails (click to view full image)

## 📸 Testing with Sample Photos

If you want to test but don't have GPS-tagged photos:
1. Take a photo with your smartphone (with location services enabled)
2. Transfer it to your computer
3. Add it to your PHOTO_DIRECTORY
4. Click "Rescan Photos" in the app

## 💡 Tips for Best Experience

- Enable location services on your phone when taking photos
- Organize photos in a single directory (app scans recursively)
- Allow the initial scan to complete (watch terminal for progress)
- Use the "Rescan Photos" button after adding new images
- Thumbnails are cached, so first load is slower than subsequent visits

---

Enjoy exploring your memories! 🗺️📷
