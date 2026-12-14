import os
import time
import random
import pandas as pd
from urllib.parse import urlparse, parse_qs, quote_plus #breaks elements of URL 
#eg "https://example.com/search?q=dust&city=Delhi"
# will be q = dust city = Delhi etc..
from selenium import webdriver #controls webbrowser
from selenium.webdriver.edge.service import Service #let use edge search
from selenium.webdriver.common.by import By #by tells how to find element
from selenium.webdriver.support.ui import WebDriverWait #wait until page number ready
from selenium.webdriver.support import expected_conditions as EC #ready made wait conditions
from webdriver_manager.microsoft import EdgeChromiumDriverManager

CSV_PATH = "chatbot_products.csv"
MAX_PRODUCTS_PER_QUERY = 10 #10 products per search query on each platform
RESTART_DRIVER_EVERY = 40 #restart Edge in background periodically to avoid session slowdown

# 100 safe, popular everyday & electronics queries (no adult/explicit items)
SEARCH_QUERIES = [
    # Microcontrollers, Electronics & Circuit Boards (20)
    "esp32 development board", "arduino uno r3", "raspberry pi 4", "stm32 development board",
    "nodemcu esp8266", "dht11 temperature humidity sensor", "ultrasonic sensor hc sr04",
    "breadboard 830 points", "jumper wires dupont", "soldering iron kit",
    "digital multimeter", "servo motor sg90", "oled display 0.96 i2c",
    "relay module 4 channel", "l298n motor driver", "ir sensor module",
    "pir motion sensor", "step down buck converter", "li ion battery 18650",
    "fpga development board",

    # Watches & Wearables (10)
    "analog watch for men", "digital sports watch", "smartwatch amoled",
    "women analog watch", "leather strap wristwatch", "stainless steel watch",
    "fitness band tracker", "chronograph watch", "kids digital watch",
    "minimalist quartz watch",

    # Clothing & Apparel (20)
    "men cotton t shirt", "men casual shirt", "men slim fit jeans",
    "men formal trousers", "men hoodie sweatshirt", "men winter jacket",
    "women cotton kurti", "women casual top", "women denim jeans",
    "women running leggings", "women ethnic dupatta", "men polo t shirt",
    "unisex cotton socks", "men track pants", "women cardigan sweater",
    "men linen shirt", "women palazzos", "sports gym t shirt",
    "raincoat waterproof", "cotton bath towel",

    # Footwear & Bags (10)
    "men running shoes", "women walking shoes", "casual sneakers",
    "leather formal shoes", "sports sandals", "laptop backpack 15.6 inch",
    "travel duffle bag", "crossbody sling bag", "men leather wallet",
    "gym duffel bag",

    # Mobile, Computer & Audio Accessories (15)
    "wireless earbuds tws", "bluetooth neckband earphones", "over ear wireless headphones",
    "mechanical gaming keyboard", "wireless optical mouse", "usb c hub multiport",
    "10000mah power bank", "gan fast charger 65w", "braided usb c cable",
    "aluminum laptop stand", "webcam 1080p full hd", "portable bluetooth speaker",
    "external ssd 1tb", "mouse pad extended", "phone tripod stand",

    # Home, Kitchen & Daily Essentials (15)
    "insulated stainless steel water bottle", "electric kettle 1.5 litre",
    "non stick frying pan", "air fryer digital", "led desk study lamp",
    "digital alarm clock", "ceramic coffee mug", "lunch box stainless steel",
    "extension board with surge protector", "handheld vacuum cleaner",
    "room humidifier", "yoga mat 6mm", "resistance bands set",
    "hair dryer 1800w", "electric toothbrush",

    # Books, Stationery & Study Gear (10)
    "scientific calculator fx 991", "spiral notebook a4", "gel pen pack",
    "whiteboard magnetic", "desk organizer", "computer networks book",
    "operating system concepts book", "python programming book",
    "data structures algorithms book", "digital logic design book"
]

#trying to find an element on page if not available return N/A

def safe_text(parent, by, selector, default="N/A"):
    try:
        txt = parent.find_element(by, selector).text.strip() #removes whitespaces \n and all
        return txt if txt else default
    except Exception:
        return default

def first_non_empty_text(parent, locators, default="N/A"):
    for by, selector in locators:
        val = safe_text(parent, by, selector, default="")
        if val:
            return val
    return default

def init_driver():
    options = webdriver.EdgeOptions()
    options.add_argument("--headless=new") #run in background without showing browser window
    options.add_argument("--window-size=1920,1080") #setting options for edge
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-gpu")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )

    service = Service(EdgeChromiumDriverManager().install()) #find driver related to edge
    driver = webdriver.Edge(service=service, options=options) 
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"}
    )

    return driver #gives control over browser

def append_to_csv(rows, csv_path=CSV_PATH):
    if not rows:
        return
    df = pd.DataFrame(rows)
    file_exists = os.path.exists(csv_path)
    df.to_csv(
        csv_path,
        mode="a", #append each scraped item immediately so progress is saved
        header=not file_exists, #write column headers only once
        index=False,
        encoding="utf-8-sig"
    )

def load_seen_keys(csv_path=CSV_PATH):
    if not os.path.exists(csv_path):
        return set()
    existing = pd.read_csv(csv_path, usecols=["Platform", "URL"])
    existing = existing.dropna(subset=["Platform", "URL"])
    return set(zip(existing["Platform"].astype(str), existing["URL"].astype(str)))

def collect_flipkart_search_urls(driver, query, max_items=10):
    urls = []
    search_url = f"https://www.flipkart.com/search?q={quote_plus(query)}"
    driver.get(search_url)
    time.sleep(random.uniform(2.5, 4.5))

    try:
        close_btn = driver.find_element(By.XPATH, "//button[contains(text(),'✕')]")
        close_btn.click()
    except Exception:
        pass

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.5);")
    time.sleep(1.5)

    anchors = driver.find_elements(By.TAG_NAME, "a")
    for a in anchors:
        href = a.get_attribute("href")
        if href and "/p/" in href and "pid=" in href:
            if href not in urls:
                urls.append(href)
        if len(urls) >= max_items:
            break
    return urls

def collect_amazon_search_urls(driver, query, max_items=10):
    urls = []
    search_url = f"https://www.amazon.in/s?k={quote_plus(query)}"
    driver.get(search_url)
    time.sleep(random.uniform(2.5, 4.5))

    links = driver.find_elements(By.CSS_SELECTOR, "div[data-component-type='s-search-result'] h2 a")
    for a in links:
        href = a.get_attribute("href")
        if href and "/dp/" in href:
            clean_url = href.split("?")[0]
            if clean_url not in urls:
                urls.append(clean_url)
        if len(urls) >= max_items:
            break
    return urls

def scrape_flipkart_product(driver, url):
    driver.get(url)
    wait = WebDriverWait(driver, 12)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(random.uniform(2.5, 4.5))

    try:
        close_btn = driver.find_element(By.XPATH, "//button[contains(text(),'✕')]")
        close_btn.click()
    except Exception:
        pass

    parsed = urlparse(url)
    pid = parse_qs(parsed.query).get("pid", ["N/A"])[0]

    # Try h1 first, then prominent product title spans in case Flipkart omits h1
    title = first_non_empty_text(driver, [
        (By.TAG_NAME, "h1"),
        (By.XPATH, "//span[string-length(normalize-space(text())) > 15][1]"),
    ])

    # Find price text starting with ₹ while skipping EMI/discount offer lines
    price = "N/A"
    price_candidates = driver.find_elements(By.XPATH, "//*[contains(text(),'₹')]")
    for el in price_candidates:
        txt = el.text.strip()
        if txt.startswith("₹") and len(txt) <= 15 and "EMI" not in txt and "off" not in txt.lower():
            price = txt
            break

    # Rating & summary fallbacks
    rating = first_non_empty_text(driver, [
        (By.XPATH, "//div[contains(@id,'productRating')]//div"),
        (By.XPATH, "//span[contains(@id,'productRating')]//div"),
        (By.XPATH, "//div[contains(@class,'XQDdHH') or contains(@class,'ipqd2A')]"),
    ])
    rating_summary = first_non_empty_text(driver, [
        (By.XPATH, "//span[contains(text(),'Ratings') and contains(text(),'Reviews')]"),
        (By.XPATH, "//span[contains(text(),'ratings') and contains(text(),'reviews')]"),
        (By.XPATH, "//div[contains(text(),'Ratings') and contains(text(),'Reviews')]"),
    ])

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.65);")
    time.sleep(2.5)

    review_blocks = driver.find_elements(
        By.XPATH,
        "//div[contains(@class,'ZmyHeo') or contains(@class,'t-ZTKy') or contains(@class,'qwjRop')]"
    )
    reviews = [r.text.replace("READ MORE", "").strip() for r in review_blocks[:5] if r.text.strip()]

    return {
        "Platform": "Flipkart",
        "Product ID": pid,
        "Title": title,
        "Price": price,
        "Rating": rating,
        "Rating Summary": rating_summary,
        "Top Reviews": " | ".join(reviews) if reviews else "No reviews found",
        "URL": url,
    }

def scrape_amazon_product(driver, url):
    driver.get(url)
    wait = WebDriverWait(driver, 12) #wait till product title appears
    wait.until(EC.presence_of_all_elements_located((By.ID, "productTitle")))
    time.sleep(random.uniform(2.5, 4.5))

    asin = "N/A"

    if "/dp/" in url:
        asin = url.split("/dp/")[1].split("/")[0].split("?")[0] #split after dp and select part after dp(index)

    title = safe_text(driver, By.ID, "productTitle") #page element by using ID
    price = safe_text(driver, By.CSS_SELECTOR, "span.a-price span.a-offscreen")

    if price == "N/A":
        whole = safe_text(driver, By.CSS_SELECTOR, "span.a-price-whole", "") #whole rupee part
        symbol = safe_text(driver, By.CSS_SELECTOR, "span.a-price-symbol", "") #currency symbol
        price = f"{symbol}{whole}" if whole else "N/A"

    rating = safe_text(driver, By.CSS_SELECTOR, "span[data-hook='rating-out-of-text']")
    rating_summary = safe_text(driver, By.ID, "acrCustomerReviewText")

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.65);")
    time.sleep(2)

    review_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-hook='review-collapsed'] span")
    reviews = [r.text.strip() for r in review_elements[:5] if r.text.strip()]

    return {
        "Platform": "Amazon",
        "Product ID": asin,
        "Title": title,
        "Price": price,
        "Rating": rating,
        "Rating Summary": rating_summary,
        "Top Reviews": " | ".join(reviews) if reviews else "No reviews found",
        "URL": url,
    }

def main():
    driver = init_driver()
    seen_keys = load_seen_keys(CSV_PATH) #skip already-scraped platform + URL pairs
    total_saved = len(seen_keys)
    since_restart = 0

    def maybe_restart_driver(current_driver):
        nonlocal since_restart
        if since_restart >= RESTART_DRIVER_EVERY:
            current_driver.quit() #close stale background browser
            since_restart = 0
            return init_driver()
        return current_driver

    try:
        # Phase 1: Scrape Flipkart across all search queries first
        print("=== PHASE 1: FLIPKART (BACKGROUND) ===")
        for idx, query in enumerate(SEARCH_QUERIES, start=1):
            print(f"\n[Flipkart {idx}/{len(SEARCH_QUERIES)}] Query: {query}")
            try:
                fk_urls = collect_flipkart_search_urls(driver, query, max_items=MAX_PRODUCTS_PER_QUERY)
                for url in fk_urls:
                    if ("Flipkart", url) in seen_keys:
                        continue
                    driver = maybe_restart_driver(driver)
                    try:
                        data = scrape_flipkart_product(driver, url)
                        data["Category Query"] = query
                        append_to_csv([data], CSV_PATH)
                        seen_keys.add(("Flipkart", url))
                        total_saved += 1
                        since_restart += 1
                        print(f"  [{total_saved}] Flipkart: {str(data['Title'])[:50]} | {data['Price']}")
                    except Exception as e:
                        print(f"  Skipped Flipkart item ({e})")
            except Exception as e:
                print(f"  Flipkart search failed for '{query}': {e}")

        # Phase 2: Scrape Amazon across all search queries next
        print("\n=== PHASE 2: AMAZON (BACKGROUND) ===")
        for idx, query in enumerate(SEARCH_QUERIES, start=1):
            print(f"\n[Amazon {idx}/{len(SEARCH_QUERIES)}] Query: {query}")
            try:
                amz_urls = collect_amazon_search_urls(driver, query, max_items=MAX_PRODUCTS_PER_QUERY)
                for url in amz_urls:
                    if ("Amazon", url) in seen_keys:
                        continue
                    driver = maybe_restart_driver(driver)
                    try:
                        data = scrape_amazon_product(driver, url)
                        data["Category Query"] = query
                        append_to_csv([data], CSV_PATH)
                        seen_keys.add(("Amazon", url))
                        total_saved += 1
                        since_restart += 1
                        print(f"  [{total_saved}] Amazon: {str(data['Title'])[:50]} | {data['Price']}")
                    except Exception as e:
                        print(f"  Skipped Amazon item ({e})")
            except Exception as e:
                print(f"  Amazon search failed for '{query}': {e}")

    except KeyboardInterrupt:
        print("\nStopped manually. All previously scraped rows are saved in CSV.")
    finally:
        driver.quit() #always close Edge browser cleanly

    print(f"\nFinished! Total saved rows in {CSV_PATH}: {total_saved}")

if __name__ == "__main__":
    main()