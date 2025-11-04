# ----------
# Import libraries
# ----------

import requests
from bs4 import BeautifulSoup

import json
import os

# ----------
# Constants
# ----------

URL = [ 
    "https://books.toscrape.com/catalogue/the-black-maria_991/index.html",
    "https://books.toscrape.com/catalogue/set-me-free_988/index.html",
    "https://books.toscrape.com/catalogue/shakespeares-sonnets_989/index.html",
]

def crawl_html( url: str ) -> BeautifulSoup:
    """
    Lấy mã HTML thô từ URL đã cho.
    """
    try:
        response = requests.get( url )
        response.raise_for_status() # Kiểm tra lỗi HTTP

        return BeautifulSoup( response.text, 'html.parser' )
    
    except Exception as e:
        print( f"Error: {e}" )
        return BeautifulSoup("", "html.parser")

def extract_product_details(soup):
    """Trích xuất chi tiết sản phẩm từ div.product_main"""

    # Tìm div product_main
    product_main = soup.find('div', class_='product_main')
    
    if not product_main:
        return {"error": "Không tìm thấy div.product_main"}
    
    product_info = {}
    
    # 1. Title
    title_elem = product_main.find('h1')
    product_info['title'] = title_elem.get_text(strip=True) if title_elem else "Không có tiêu đề"
    
    # 2. Price
    price_elem = product_main.find('p', class_='price_color')
    product_info['price'] = price_elem.get_text(strip=True) if price_elem else "Không có giá"
    
    # 3. Availability
    availability_elem = product_main.find('p', class_='instock')
    if availability_elem:
        # Lấy text và loại bỏ các icon/text thừa
        availability_text = availability_elem.get_text(strip=True)
        # Lọc ra số lượng nếu có
        import re
        stock_match = re.search(r'\((\d+) available\)', availability_text)
        product_info['availability'] = int(stock_match.group(1)) if stock_match else None

    else:
        product_info['availability'] = 0
    
    # 4. Star Rating
    star_rating_elem = product_main.find('p', class_='star-rating')
    if star_rating_elem:
        rating_classes = star_rating_elem.get('class', [])
        # Tìm class chứa rating (One, Two, Three, Four, Five)
        rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
        for cls in rating_classes:
            if cls in rating_map:
                product_info['star_rating'] = rating_map[cls]
                break
        else:
            product_info['star_rating'] = 0
    else:
        product_info['star_rating'] = 'Không có đánh giá'
    
    return product_info

def save_html( soup: BeautifulSoup, filename="debug_page.html" ):
    """Lưu HTML từ soup object ra file"""
    try:
        with open( filename, 'w', encoding='utf-8' ) as file:
            file.write( soup.prettify() )
        print( f"✅ Đã lưu HTML vào: { filename }" )
    
    except Exception as e:
        print( f"❌ Lỗi khi lưu file: { e }" )

# ----------
# Main
# ----------

if __name__ == "__main__":

    data = {}

    for url in URL:

        print()

        # Extract
        soup = crawl_html( url )
        product_details = extract_product_details( soup )
        product_details[ 'url' ] = url

        for key, value in product_details.items():
            print( f"  { key }: { value }" )

        # Load
        filename = url.split( "/" )[-2]

        folder_path = "../html_backup"
        html_filename = url.split( "/" )[-2] + ".html"
        full_path = os.path.join(folder_path, html_filename)
        save_html( soup, full_path )

        data[ filename ] = product_details

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
