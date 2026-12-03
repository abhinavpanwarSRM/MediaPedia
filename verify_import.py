"""
Script to verify songs imported into MongoDB
"""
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

def verify_import():
    """Check what's in the database"""
    
    # Get total count
    total = author_songs_collection.count_documents({})
    print(f"📊 Total songs in database: {total}")
    
    if total == 0:
        print("⚠️ No songs found in database!")
        return
    
    # Get first 20 songs
    print("\n📝 First 20 songs:")
    songs = list(author_songs_collection.find().sort('position', 1).limit(20))
    for song in songs:
        print(f"  #{song['position']}: {song['name']}")
    
    # Get last 10 songs
    print(f"\n📝 Last 10 songs:")
    last_songs = list(author_songs_collection.find().sort('position', -1).limit(10))
    for song in reversed(last_songs):
        print(f"  #{song['position']}: {song['name']}")
    
    # Count songs with artists (containing —)
    with_artist = author_songs_collection.count_documents({'name': {'$regex': '—'}})
    without_artist = total - with_artist
    
    print(f"\n📈 Statistics:")
    print(f"  Songs with artist name: {with_artist}")
    print(f"  Songs without artist: {without_artist}")
    
    # Sample songs with specific artists
    print(f"\n🎤 Sample by popular artists:")
    
    artists = ['Yo Yo Honey Singh', 'Arijit Singh', 'Eminem', 'Taylor Swift', 'Maroon 5']
    for artist in artists:
        count = author_songs_collection.count_documents({'name': {'$regex': artist, '$options': 'i'}})
        if count > 0:
            print(f"  {artist}: {count} songs")
            samples = list(author_songs_collection.find({'name': {'$regex': artist, '$options': 'i'}}).limit(3))
            for s in samples:
                print(f"    - {s['name']}")
    
    # Check position range
    min_pos = author_songs_collection.find_one(sort=[('position', 1)])
    max_pos = author_songs_collection.find_one(sort=[('position', -1)])
    
    print(f"\n🔢 Position range:")
    print(f"  Min position: {min_pos['position']}")
    print(f"  Max position: {max_pos['position']}")
    print(f"  Expected max: {total - 1}")
    
    if max_pos['position'] != total - 1:
        print(f"  ⚠️ Warning: Position gap detected!")
    else:
        print(f"  ✅ Positions are sequential")
    
    # Check for duplicates
    pipeline = [
        {'$group': {'_id': '$name', 'count': {'$sum': 1}}},
        {'$match': {'count': {'$gt': 1}}}
    ]
    duplicates = list(author_songs_collection.aggregate(pipeline))
    
    if duplicates:
        print(f"\n⚠️ Found {len(duplicates)} duplicate song names:")
        for dup in duplicates[:5]:
            print(f"  - {dup['_id']} (appears {dup['count']} times)")
    else:
        print(f"\n✅ No duplicate song names found")
    
    # Random sample
    print(f"\n🎲 Random 5 songs:")
    random_songs = list(author_songs_collection.aggregate([{'$sample': {'size': 5}}]))
    for song in random_songs:
        print(f"  #{song['position']}: {song['name']}")

if __name__ == '__main__':
    try:
        verify_import()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
