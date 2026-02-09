#!/bin/bash
# PhotoMap Setup Script for Conda

echo "========================================="
echo "PhotoMap - Conda Setup Script"
echo "========================================="
echo ""

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo "❌ Conda is not installed or not in PATH."
    echo "Please install Anaconda or Miniconda first."
    exit 1
fi

echo "✓ Found conda"

# Create conda environment
echo ""
echo "Creating conda environment 'photomap'..."
conda env create -f environment.yml

# Create data directory if it doesn't exist
mkdir -p data/thumbnails

echo ""
echo "========================================="
echo "✓ Setup complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Edit config.py and set your PHOTO_DIRECTORY"
echo "2. Run the application:"
echo "   conda activate photomap"
echo "   python app.py"
echo "3. Open http://127.0.0.1:5000 in your browser"
echo ""
