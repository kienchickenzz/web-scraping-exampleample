from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
from datetime import datetime
import re

app = FastAPI()

# Cache đơn giản lưu trong memory
class SimpleCache:
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._timestamp: Dict[str, float] = {}
    
    def set(self, key: str, value: Any):
        self._cache[key] = value
        self._timestamp[key] = datetime.now().timestamp()
    
    def get(self, key: str) -> Optional[Any]:
        return self._cache.get(key)
    
    def exists(self, key: str) -> bool:
        return key in self._cache
    
    def delete(self, key: str):
        if key in self._cache:
            del self._cache[key]
            del self._timestamp[key]
    
    def clear(self):
        self._cache.clear()
        self._timestamp.clear()

# Khởi tạo cache
cache = SimpleCache()

# Load data từ file JSON
def load_books():
    try:
        with open("server_data.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}

# Lưu data vào file JSON
def save_books(books):
    with open("server_data.json", "w", encoding="utf-8") as file:
        json.dump(books, file, indent=2, ensure_ascii=False)

# Model cho book mới
class Book(BaseModel):
    title: str
    author: str
    year: int
    country: str

# Load data khi startup
books_data = load_books()

# Khởi tạo cache với dữ liệu ban đầu
def initialize_cache():
    cache.set("all_books", books_data)
    print("Cache initialized with initial data")

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Books API",
        "cache_info": f"Cache has {len(cache._cache)} entries"
    }


@app.get("/books")
def get_books(country: Optional[str] = None):
    """
    GET /books - Return all books
    GET /books?country=<country_name> - Return books from specific country
    """
    cache_key = f"all_books{'_' + country if country else ''}"

    if cache.exists(cache_key):
        print(f"Cache HIT for key: {cache_key}")
        return cache.get(cache_key)

    print(f"Cache MISS for key: {cache_key}")

    all_books = list(books_data.values())

    if country:
        filtered_books = [
            book for book in all_books
            if book.get("country", "").lower() == country.lower()
        ]
        cache.set(cache_key, filtered_books)
        return filtered_books
    else:
        cache.set(cache_key, all_books)
        return all_books


@app.post("/books")
def add_book(book: Book):
    """
    POST /books - Add a new book
    """
    global books_data

    # Check if book already exists
    for existing in books_data.values():
        if existing["title"].lower() == book.title.lower():
            raise HTTPException(status_code=400, detail="Book with this title already exists")

    # Tạo slug an toàn từ title
    slug = re.sub(r'[^a-z0-9]+', '-', book.title.lower()).strip('-')

    new_book = {
        "title": book.title,
        "author": book.author,
        "year": book.year,
        "country": book.country
    }

    books_data[slug] = new_book
    save_books(books_data)

    # Cập nhật cache
    cache.delete("all_books")
    for key in list(cache._cache.keys()):
        if key.startswith("all_books_"):
            cache.delete(key)
    cache.set("all_books", books_data)

    return {
        "message": "Book added successfully",
        "book": {slug: new_book},
        "cache_updated": True
    }


@app.delete("/books/{slug}")
def delete_book(slug: str):
    """
    DELETE /books/<slug> - Delete a book by slug
    """
    global books_data

    if slug not in books_data:
        raise HTTPException(status_code=404, detail="Book not found")

    deleted_book = books_data.pop(slug)
    save_books(books_data)

    # Cập nhật cache
    cache.delete("all_books")
    for key in list(cache._cache.keys()):
        if key.startswith("all_books_"):
            cache.delete(key)

    return {
        "message": "Book deleted successfully",
        "book": deleted_book,
        "cache_updated": True
    }


# Endpoint để xem trạng thái cache (cho debug)
@app.get("/cache/status")
def get_cache_status():
    """Get current cache status for debugging"""
    return {
        "cache_entries": len(cache._cache),
        "cache_keys": list(cache._cache.keys()),
        "cache_size": sum(len(str(value)) for value in cache._cache.values())
    }

# Endpoint để xóa cache (cho debug)
@app.delete("/cache/clear")
def clear_cache():
    """Clear all cache (for debugging)"""
    cache.clear()
    return {"message": "Cache cleared successfully"}

# Khởi tạo cache khi startup
initialize_cache()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)