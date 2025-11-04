# ----------
# Libraries
# ----------

import requests
import random
import json

from typing import Any

# ----------
# Constants
# ----------

INPUT_FILE = "data.json" 
OUTPUT_FILE = "books_with_country.json"


def fetch_random_countries(count: int) -> list[str]:
    """
    Fetch random country names from RestCountries API
    
    Args:
        count: Number of random countries to fetch
        
    Returns:
        List of country names
    """
    url = "https://restcountries.com/v3.1/all"
    params = {'fields': 'name'}
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        countries = response.json()
        sampled_countries = random.sample(countries, min(count, len(countries)))
        country_names = [country['name']['common'] for country in sampled_countries]
        
        return country_names
        
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Error fetching countries: {e}")
        return ["United States", "United Kingdom", "Germany", "France", "Japan"][:count]


def add_publisher_countries(books_data: dict[str, Any]) -> dict[str, Any]:
    """
    Add unique publisher_country to each book
    
    Args:
        books_data: Dictionary containing book data
        
    Returns:
        Updated books data with publisher_country field
    """
    num_books = len(books_data)
    country_names = fetch_random_countries(num_books)
    
    for i, book_key in enumerate(books_data.keys()):
        country = country_names[i] if i < len(country_names) else "Unknown"
        books_data[book_key]["publisher_country"] = country
    
    return books_data


def process_books_file(input_file: str, output_file: str) -> dict[str, Any]:
    """
    Process books JSON file and add publisher countries
    
    Args:
        input_file: Path to input JSON file
        output_file: Path to output JSON file (optional)
        
    Returns:
        Processed books data
    """
    try:
        # Read input file
        with open(input_file, 'r', encoding='utf-8') as file:
            books_data = json.load(file)
        
        print(f"📚 Loaded {len(books_data)} books from {input_file}")
        
        # Add publisher countries
        updated_books = add_publisher_countries(books_data)
        
        # Set output filename
        if not output_file:
            output_file = f"updated_{input_file}"
        
        # Write to output file
        with open(output_file, 'w', encoding='utf-8') as file:
            json.dump(updated_books, file, indent=2, ensure_ascii=False)
        
        print(f"✅ Successfully added publisher countries to {output_file}")
        
        # Display results
        print("\n🎯 Books with their publisher countries:")
        for book_key, book_data in updated_books.items():
            print(f"   📖 {book_data.get('title', 'Unknown')} → 🌍 {book_data.get('publisher_country', 'Unknown')}")
        
        return updated_books
        
    except Exception as e:
        print( f"Error: { e }" )
        return {}

# ----------
# Main
# ----------

if __name__ == "__main__":
    
    processed_books = process_books_file(INPUT_FILE, OUTPUT_FILE)
