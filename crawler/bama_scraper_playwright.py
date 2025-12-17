# crawler\bama_scraper_playwright.py
import os
import re
import sqlite3
import time
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

# ====== تنظیمات - حتما مسیر را با مسیر پروژه‌ی خودت تطبیق بده ======
DB_PATH = r"D:\HappyNewLife\Portfolio\bama_project\database\cars.db"
BASE_URL = "https://bama.ir/car"
NUM_PAGES = 10   # تعداد صفحاتی که می‌خوای کراول کنی (مثال: 10 -> حدود 2000 آگهی در کل بسته به سایت)
HEADLESS = True  # True: بدون UI ، False: صفحه را باز می‌کند (برای دیباگ مفید است)

# ====== اطمینان از وجود پوشه دیتابیس و ایجاد جدول ======
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def create_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS cars (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT,
        model TEXT,
        year INTEGER,
        mileage INTEGER,      -- به کیلومتر به عنوان عدد
        trim TEXT,
        price INTEGER,        -- به تومان به عنوان عدد
        city TEXT,
        url TEXT UNIQUE
    )
    """)
    conn.commit()
    conn.close()

create_db()

# ====== توابع کمکی ======
def clean_number(text: str) -> int | None:
    if not text:
        return None
    # حذف فاصله، ویرگول، حروف و نگه داشتن ارقام
    digits = re.findall(r"\d+", text.replace(",", "").replace("،", ""))
    if not digits:
        return None
    # اغلب قیمت‌ها بزرگ‌اند؛ join همهٔ گروه‌ها و تبدیل به int
    return int("".join(digits))

def normalize_km(text: str) -> int | None:
    if not text:
        return None
    # مثال: "120,000 km" یا "120000 km" یا "صفر کیلومتر"
    if "صفر" in text or "۰" in text and "کیلومتر" in text:
        return 0
    digits = re.findall(r"\d+", text.replace(",", ""))
    if not digits:
        return None
    return int("".join(digits))

def save_car_to_db(car: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("""
            INSERT OR IGNORE INTO cars (brand, model, year, mileage, trim, price, city, url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            car.get("brand"),
            car.get("model"),
            car.get("year"),
            car.get("mileage"),
            car.get("trim"),
            car.get("price"),
            car.get("city"),
            car.get("url"),
        ))
        conn.commit()
        # check if actually inserted
        if c.rowcount:
            print("Inserted:", car["url"])
            return True
        else:
            # already existed
            return False
    except Exception as e:
        print("DB Error:", e)
        return False
    finally:
        conn.close()

# ====== استخراج از یک عنصر آگهی ======
def parse_element(elem, page):
    try:
        # لینک آگهی (a element)
        url_attr = elem.get_attribute("href")
        url = urljoin(BASE_URL, url_attr) if url_attr else None

        # عنوان شامل برند و مدل: داخل .bama-ad__title
        title_text = ""
        title_handle = elem.query_selector(".bama-ad__title")
        if title_handle:
            title_text = title_handle.inner_text().strip()
        # brand, model split by '،' (persian comma)
        brand = model = ""
        if "،" in title_text:
            parts = [p.strip() for p in title_text.split("،")]
            brand = parts[0] if len(parts) > 0 else ""
            model = " ".join(parts[1:]) if len(parts) > 1 else ""
        else:
            # fallback: whole as brand
            brand = title_text

        # detail row (year, mileage, trim)
        year = None
        mileage = None
        trim = ""
        detail_row = elem.query_selector(".bama-ad__detail-row")
        if detail_row:
            # سال: معمولاً اولین span
            span_nodes = detail_row.query_selector_all("span")
            if span_nodes and len(span_nodes) >= 1:
                year_text = span_nodes[0].inner_text().strip()
                # try extract 4-digit (e.g., 1404 or 2025) - take persian digits too
                d = re.search(r"\d{3,4}", year_text)
                if d:
                    try:
                        year = int(d.group(0))
                    except:
                        year = None
            # mileage
            km_elem = detail_row.query_selector(".dir-ltr")
            if km_elem:
                mileage = normalize_km(km_elem.inner_text().strip())
            # trim
            trim_elem = detail_row.query_selector(".bama-ad__detail-trim")
            if trim_elem:
                trim = trim_elem.inner_text().strip()

        # price
        price = None
        price_elem = elem.query_selector(".bama-ad__price")
        if price_elem:
            price_val = price_elem.inner_text().strip()
            price = clean_number(price_val)

        # city/location
        city = ""
        addr_elem = elem.query_selector(".bama-ad__address")
        if addr_elem:
            city = addr_elem.inner_text().strip()

        car = {
            "brand": brand or None,
            "model": model or None,
            "year": year,
            "mileage": mileage,
            "trim": trim or None,
            "price": price,
            "city": city or None,
            "url": url
        }
        return car
    except Exception as e:
        print("Parse element error:", e)
        return None

# ====== اسکرپ صفحه ======
def scrape_page_sync(browser, page_num: int):
    page = browser.new_page()
    page_url = f"{BASE_URL}?page={page_num}"
    print(f"Opening {page_url} ...")
    page.goto(page_url, wait_until="domcontentloaded", timeout=30000)
    # صبر اضافه برای رندر کامل، lazy load ها و script ها
    page.wait_for_timeout(1500)
    # منتظر selector کلی که آگهی‌ها را بارگذاری کند
    try:
        page.wait_for_selector("a.bama-ad.listing, .bama-ad-holder a.bama-ad.listing", timeout=10000)
    except Exception:
        # اگر selector نیامد، ادامه می‌دهیم ولی ممکن است لیست خالی باشد
        pass

    # پیدا کردن همهٔ آگهی‌ها
    elems = page.query_selector_all("a.bama-ad.listing")
    if not elems:
        # fallback: بعضی صفحات آگهی‌ها را داخل .bama-ad-holder قرار می‌دهند
        elems = page.query_selector_all(".bama-ad-holder a.bama-ad.listing")
    print(f"Found {len(elems)} ad elements on page {page_num}")

    new_count = 0
    for el in elems:
        car = parse_element(el, page)
        if car and car.get("url"):
            inserted = save_car_to_db(car)
            if inserted:
                new_count += 1
    page.close()
    print(f"Page {page_num}: {new_count} new listings added.")
    return new_count

# ====== Main ======
def main():
    total_new = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS, args=["--no-sandbox"])
        try:
            for i in range(1, NUM_PAGES + 1):
                try:
                    new = scrape_page_sync(browser, i)
                    total_new += new
                    # رعایت تأخیر بین صفحات
                    time.sleep(1.0)
                except Exception as e:
                    print(f"Error scraping page {i}: {e}")
            print("Scraping finished. Total new:", total_new)
        finally:
            browser.close()

if __name__ == "__main__":
    main()
