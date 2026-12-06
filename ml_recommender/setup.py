"""
Setup script to preprocess the music dataset and generate model files
Run this once before starting the ML API
"""
import sys
import os

# Change to ml_recommender directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("\n" + "="*60)
print("🎵 ML Recommendation System Setup")
print("="*60)
print("\nThis will:")
print("1. Load the Spotify dataset (spotify_millsongdata.csv)")
print("2. Clean and preprocess the lyrics")
print("3. Generate TF-IDF vectors")
print("4. Calculate cosine similarity matrix")
print("5. Save models to disk (df_cleaned.pkl, cosine_sim.pkl)")
print("\n⏱️  This may take 2-5 minutes depending on your system...")
print("="*60 + "\n")

# Check if CSV exists
if not os.path.exists('spotify_millsongdata.csv'):
    print("❌ ERROR: spotify_millsongdata.csv not found!")
    print("Please make sure the CSV file is in the ml_recommender folder.")
    sys.exit(1)

# Run preprocessing
try:
    print("Starting preprocessing...\n")
    exec(open('preprocess.py').read())
    
    print("\n" + "="*60)
    print("✅ Setup complete!")
    print("="*60)
    print("\nModel files created:")
    print("  ✓ df_cleaned.pkl")
    print("  ✓ cosine_sim.pkl")
    print("  ✓ tfidf_matrix.pkl")
    print("\nYou can now start the ML API:")
    print("  python ml_api.py")
    print("="*60 + "\n")
    
except Exception as e:
    print("\n" + "="*60)
    print("❌ Setup failed!")
    print("="*60)
    print(f"\nError: {str(e)}")
    print("\nPlease check:")
    print("1. All required packages are installed (requirements.txt)")
    print("2. spotify_millsongdata.csv is in the correct location")
    print("="*60 + "\n")
    sys.exit(1)
