"""
Script to import songs from text file into MongoDB author_songs collection
"""
import re
from datetime import datetime
from pymongo import MongoClient
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Connect to MongoDB
MONGO_URI = os.getenv('MONGO_URI')
client = MongoClient(MONGO_URI)
db = client['mediapedia']  # Correct database name
author_songs_collection = db.author_songs

def clean_song_name(line):
    """Clean and extract song name from line"""
    # Remove leading/trailing whitespace
    line = line.strip()
    
    # Skip empty lines
    if not line:
        return None
    
    # Remove "Not identifiable from filename" suffix
    line = re.sub(r'\s*—\s*Not identifiable from filename\s*$', '', line)
    
    # Clean up common artifacts
    line = re.sub(r'\s*\(Official.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*\[Official.*?\]', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*Official Music Video', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*\(Music Video\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*\[Music Video\]', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*Audio Jukebox', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*Full Song', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*New Video.*$', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*Latest Punjabi Songs.*$', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*Speed Re.*$', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*320\s*$', '', line)
    line = re.sub(r'\s*\d+p\s*$', '', line)
    line = re.sub(r'\s*HD\s*', ' ', line)
    line = re.sub(r'\s*\(Remix.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*\[Remix.*?\]', '', line, flags=re.IGNORECASE)
    line = re.sub(r'www\..*?\.\w+\s*', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\(.*?\.com.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\[.*?\.com.*?\]', '', line, flags=re.IGNORECASE)
    line = re.sub(r'bestwap\.in\s*', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\(RaagJatt\.com.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\(Raag\.Fm.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\(MyMp3Song.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\(NewDjSongRemix.*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'Mp3 Song.*$', '', line, flags=re.IGNORECASE)
    line = re.sub(r'Song\s*$', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\(From .*?\)', '', line, flags=re.IGNORECASE)
    line = re.sub(r'Original Motion Picturetrack', '', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*feat\.?\s*', ' ft. ', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*featuring\s*', ' ft. ', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*Ft\s+', ' ft. ', line)
    
    # Remove extra whitespace
    line = re.sub(r'\s+', ' ', line).strip()
    
    # Remove trailing special characters
    line = re.sub(r'[,.\-—]+$', '', line).strip()
    
    # Skip if empty after cleaning
    if not line or line == '—':
        return None
    
    # Skip if it's just a file extension or junk
    if len(line) < 3:
        return None
    
    return line

def import_songs():
    """Read songs from file and import to MongoDB"""
    
    file_path = r'C:\Users\Abhinav\Downloads\song_name_artist_extracted.txt'
    
    # Read file
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    print(f"📄 Read {len(lines)} lines from file")
    
    # Clean and filter songs
    songs = []
    seen = set()  # Track duplicates
    
    for line in lines:
        cleaned = clean_song_name(line)
        if cleaned and cleaned.lower() not in seen:
            songs.append(cleaned)
            seen.add(cleaned.lower())
    
    print(f"✅ Found {len(songs)} unique songs after cleaning")
    
    # Get current max position in DB
    last_song = author_songs_collection.find_one(sort=[('position', -1)])
    next_position = (last_song['position'] + 1) if last_song else 0
    
    print(f"📊 Starting position: {next_position}")
    
    # Prepare bulk insert
    songs_to_insert = []
    for song_name in songs:
        songs_to_insert.append({
            'name': song_name,
            'position': next_position,
            'created_at': datetime.utcnow()
        })
        next_position += 1
    
    # Insert into MongoDB
    if songs_to_insert:
        result = author_songs_collection.insert_many(songs_to_insert)
        print(f"🎵 Successfully inserted {len(result.inserted_ids)} songs into MongoDB!")
    else:
        print("⚠️ No songs to insert")
    
    # Print sample of imported songs
    print("\n📝 Sample of imported songs:")
    for i, song in enumerate(songs[:10], 1):
        print(f"  {i}. {song}")
    
    if len(songs) > 10:
        print(f"  ... and {len(songs) - 10} more")
    
    # Show total count in DB
    total_in_db = author_songs_collection.count_documents({})
    print(f"\n✨ Total songs in database: {total_in_db}")
    
    return len(songs)

if __name__ == '__main__':
    try:
        count = import_songs()
        print(f"\n✅ Import complete! Added {count} songs to your music collection.")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
