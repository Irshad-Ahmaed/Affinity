import time
import json
from typing import List, Dict
from urllib.parse import quote, urljoin

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options


class MDComputersScraper:
    BASE_URL = "https://mdcomputers.in"
    SEARCH_URL = f"{BASE_URL}/?route=product/search&search="

    def __init__(self, headless: bool = True):
        self.driver = self._init_driver(headless)

    def _init_driver(self, headless: bool):
        options = Options()
        if headless:
            options.add_argument("--headless=new")

        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        )

        return webdriver.Chrome(options=options)

    def search(self, term: str):
        url = self.SEARCH_URL + quote(term)
        print(f"\n🔍 Searching: {url}")

        self.driver.get(url)

        # Wait until ANY product card or grid appears
        WebDriverWait(self.driver, 20).until(
            EC.any_of(
                EC.presence_of_element_located((By.CLASS_NAME, "product-layout")),
                EC.presence_of_element_located((By.CLASS_NAME, "product-thumb")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "[class*='product']"))
            )
        )

        time.sleep(3)  # let JS finish

        soup = BeautifulSoup(self.driver.page_source, "lxml")
        return self._parse_products(soup)

    def _parse_products(self, soup):
        products = []

        cards = (
            soup.select(".product-layout")
            or soup.select(".product-thumb")
            or soup.select("div[class*='product']")
        )

        print(f"✅ Found {len(cards)} product containers")

        for card in cards:
            product = self._extract_product(card)
            if product:
                products.append(product)

        return products


    def _extract_product(self, card):
        product = {}

        name_tag = (
            card.select_one("h4 a") or
            card.select_one("a[title]") or
            card.select_one("a[href*='product']")
        )

        if not name_tag:
            return None

        product["name"] = name_tag.get_text(strip=True)
        product["url"] = urljoin(self.BASE_URL, name_tag.get("href"))

        price_tag = (
            card.select_one(".price-new") or
            card.select_one(".price") or
            card.select_one("span[class*='price']")
        )

        if price_tag:
            product["price"] = price_tag.get_text(" ", strip=True)

        return product


    def close(self):
        self.driver.quit()


def main():
    scraper = MDComputersScraper(headless=True)

    term = input("Enter product name: ").strip()
    if not term:
        print("❌ Empty search not allowed")
        return

    products = scraper.search(term)

    if not products:
        print("❌ No products found")
    else:
        for i, p in enumerate(products, 1):
            print("\n" + "=" * 60)
            print(f"{i}. {p['name']}")
            print(f"Price: {p.get('price', 'N/A')}")
            print(f"URL: {p['url']}")

        with open("products.json", "w", encoding="utf-8") as f:
            json.dump(products, f, indent=2, ensure_ascii=False)

        print("\n💾 Saved to products.json")

    scraper.close()


if __name__ == "__main__":
    main()
