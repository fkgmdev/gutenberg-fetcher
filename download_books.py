import os
import requests
import time
from pathlib import Path

def read_books_file(file_path):
    """
    Read the books file.
    Expected format: Each line has: language,book_id,book_name
    Example: english,2600,war_and_peace
    Or just: 2600 (if you want to organize manually)
    """
    books = {}
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            parts = line.split(',')
            
            if len(parts) >= 3:
                # Format: language,id,name
                language = parts[0].strip().lower()
                book_id = parts[1].strip()
                book_name = parts[2].strip()
                
                if language not in books:
                    books[language] = []
                books[language].append((book_id, book_name))
            
            elif len(parts) == 1:
                # Format: just the ID
                # You'll need to organize these manually or put all in a default folder
                book_id = parts[0].strip()
                if 'default' not in books:
                    books['default'] = []
                books['default'].append((book_id, f"book_{book_id}"))
            
            else:
                print(f"⚠️ Skipping invalid line: {line}")
    
    return books

def download_book(book_id, book_name, language_folder):
    """Download a single book from Project Gutenberg."""
    # Create the URL for the .txt file
    url = f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"
    
    # Create the filename
    filename = os.path.join(language_folder, f"{book_name}.txt")
    
    # Skip if already downloaded
    if os.path.exists(filename):
        file_size = os.path.getsize(filename) / 1024
        print(f"  ✓ Already exists: {book_name}.txt ({file_size:.1f} KB)")
        return True
    
    try:
        print(f"  Downloading: {book_name} (ID: {book_id})...")
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            with open(filename, 'wb') as f:
                f.write(response.content)
            file_size = len(response.content) / 1024
            print(f"  ✓ Saved: {book_name}.txt ({file_size:.1f} KB)")
            return True
        else:
            print(f"  ✗ Failed (HTTP {response.status_code}): {book_name} (ID: {book_id})")
            return False
    except Exception as e:
        print(f"  ✗ Error downloading {book_name}: {e}")
        return False

def download_all_books(books_file='books.txt', output_dir='gutenberg_books'):
    """Download all books listed in the books file."""
    
    # Read the books file
    books = read_books_file(books_file)
    
    if not books:
        print("❌ No books found in the file. Check the format.")
        return
    
    # Create base directory
    base_dir = output_dir
    os.makedirs(base_dir, exist_ok=True)
    
    total_books = sum(len(book_list) for book_list in books.values())
    downloaded = 0
    failed = 0
    
    print(f"📚 Found {total_books} books to download\n")
    
    for language, book_list in books.items():
        # Create language folder
        lang_dir = os.path.join(base_dir, language)
        os.makedirs(lang_dir, exist_ok=True)
        
        print(f"\n{'='*50}")
        print(f"LANGUAGE: {language.upper()}")
        print(f"{'='*50}")
        print(f"Books to download: {len(book_list)}\n")
        
        # Download each book
        for book_id, book_name in book_list:
            if download_book(book_id, book_name, lang_dir):
                downloaded += 1
            else:
                failed += 1
            time.sleep(2)  # Be polite to the server
    
    print(f"\n{'='*50}")
    print(f"📊 DOWNLOAD COMPLETE!")
    print(f"✅ Successfully downloaded: {downloaded}")
    print(f"❌ Failed: {failed}")
    print(f"📂 Total: {total_books}")
    print(f"📁 Files saved in: {base_dir}/")

def create_template_file():
    """Create a template books.txt file."""
    template = """# books.txt - Format: language,book_id,book_name
# Lines starting with # are ignored
# 
# Example:
# english,2600,war_and_peace
# french,13951,trois_mousquetaires

# ENGLISH
english,2701,moby_dick
english,2600,war_and_peace
english,13514,les_miserables

# FRENCH
french,13951,trois_mousquetaires
french,16449,vingt_mille_lieues
french,19689,notre_dame

# ITALIAN
italian,18843,promessi_sposi
italian,8800,divina_commedia
italian,17792,decamerone

# SPANISH
spanish,2000,don_quijote
spanish,48787,regenta
spanish,47780,fortunata_jacinta

# GERMAN
german,2229,faust
german,2407,werther
german,26697,krieg_frieden
"""
    
    with open('books.txt', 'w', encoding='utf-8') as f:
        f.write(template)
    
    print("✅ Created template file: books.txt")
    print("Edit this file with your book IDs and run the script again.")

if __name__ == "__main__":
    # Check if books.txt exists
    if not os.path.exists('books.txt'):
        print("📝 books.txt not found. Creating template...")
        create_template_file()
        print("\nPlease edit books.txt with your book IDs and run again.")
    else:
        # Download all books
        download_all_books()
