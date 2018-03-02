import requests
import os, shutil, sys
from bs4 import BeautifulSoup

SCRAPE_DIR = "data"

def scrape_default(DOM):
    print("TODO: Default scraping method")

# ============================
# Site-specific scrape-methods
# ============================
def scrape_emag(DOM):
    """Returns urls of images scraped for DOM specific for milk webpage"""

    products = list(DOM.select("a.js-product-url"))
    images = list(map(lambda pr: list(pr.select("img")), products))
    return list(map(lambda img: img[0]["src"] if len(img) == 1 else "", images))
    
def get_next_page_emag(DOM, sub_pages_visited):
    pagination_list = DOM.find(id="listing-paginator")
    _list = list(pagination_list.select("a[aria-label='Next']"))
    if len(_list) == 1 and (not _list[0]["href"] in sub_pages_visited):
        return _list[0]["href"]
    return ""

def scrape_cora(DOM):
    products = list(DOM.select("div.product-image"))
    print(products[0])
    images = list(map(lambda pr: list(pr.select("img")), products))
    return list(map(lambda img: img[0]["src"] if len(img) == 1 else "", images))

def get_next_page_cora(DOM, sub_pages_visited):
    return ""
# ============================
# General scraping based on site-specific functions
# ============================
def scrape_images_from_site(ingredient, sub_pages_visited):
    """Saves images found on url of an ingredient"""

    print("Scraping: " + ingredient["name"] + " from: " + ingredient["url"])

    dir = os.path.join(SCRAPE_DIR, ingredient["name"])
    if (not ingredient["additive"]):
        rmdir_if_exists(dir)
    mkdir_if_not_exists(dir)

    # get DOM of page    
    try:
        page = requests.get(ingredient["url"])
    except requests.exceptions.RequestException as e:
        print("Error: -------------")
        print(e)
        return

    DOM = BeautifulSoup(page.content, "html.parser")

    # scrape urls
    url_list = ingredient["method_scrape"](DOM)

    # image counting
    if ingredient["additive"]:
        nr = len(os.listdir(dir)) + 1
    else:
        nr = 1

    # downloading
    for url in url_list:
        if (url == ""):
            continue

        IMG = requests.get(url).content    
        image_name = "image_" + ingredient["name"] + "_" + str(nr) + ".jpg"
        path = os.path.join(dir, image_name)
        with open(path, "wb") as file:
            file.write(IMG)
        nr = nr + 1
    
    # scrape next page too, if page has pagination
    sub_pages_visited.append(ingredient["url"].replace(ingredient["base_url"], "")) # visited subpage
    next_page_url = ingredient["method_get_next_page"](DOM, sub_pages_visited)
    if not next_page_url == "":
        ingredient["additive"] = True
        ingredient["url"] = join_url(ingredient["base_url"], next_page_url)
        scrape_images_from_site(ingredient, sub_pages_visited)


# ===================================
INGREDIENTS = [{
    "name":                 "milk",
    "base_url":             "https://www.emag.ro",
    "url":                  "https://www.emag.ro/supermarket/lapte/c?ref=subcat_2_0",
    "method_scrape":        scrape_emag,
    "method_get_next_page": get_next_page_emag,
    "scrape":               False, # if False, this item will be skipped
    "additive":             False  # if True, existing folder won't be deleted
}, {
    "name":                 "cheese",
    "base_url":             "https://www.emag.ro",
    "url":                  "https://www.emag.ro/supermarket/cascaval/c",
    "method_scrape":        scrape_emag,
    "method_get_next_page": get_next_page_emag,
    "scrape":               False,
    "additive":             False
}, {
    "name":                 "curd-cheese",
    "base_url":             "https://www.emag.ro",
    "url":                  "https://www.emag.ro/supermarket/branza/c",
    "method_scrape":        scrape_emag,
    "method_get_next_page": get_next_page_emag,
    "scrape":               False,
    "additive":             False
}, {
    "name":                 "egg",
    "base_url":             "https://www.emag.ro",
    "url":                  "https://www.emag.ro/supermarket/oua/c",
    "method_scrape":        scrape_emag,
    "method_get_next_page": get_next_page_emag,
    "scrape":               False,
    "additive":             False
}, {
    "name":                 "yogurt",
    "base_url":             "https://www.emag.ro",
    "url":                  "https://www.emag.ro/supermarket/iaurt-simplu/c",
    "method_scrape":        scrape_emag,
    "method_get_next_page": get_next_page_emag,
    "scrape":               False,
    "additive":             False
}, {
    "name":                 "butter",
    "base_url":             "https://www.emag.ro",
    "url":                  "https://www.emag.ro/supermarket/unt-margarina/c",
    "method_scrape":        scrape_emag,
    "method_get_next_page": get_next_page_emag,
    "scrape":               False,
    "additive":             False
}, {
    "name":                 "meat",
    "base_url":             "https://www.cora.ro",
    "url":                  "https://www.cora.ro/alimente/carne",
    "method_scrape":        scrape_cora,
    "method_get_next_page": get_next_page_cora,
    "scrape":               True,
    "additive":             False
}
];

# ===================================
def mkdir_if_not_exists(path):
    if not os.path.exists(path):
        os.makedirs(path)

def rmdir_if_exists(path):
    if os.path.exists(path):
        shutil.rmtree(path)

def join_url(base, custom):
    return base + custom
    
# ===================================
def main():
    # ================
    # create scrape dir
    # ================
    mkdir_if_not_exists(SCRAPE_DIR)
    # ================
    # scrape products
    # ================
    for ingredient in INGREDIENTS:
        if ingredient["scrape"]:
            scrape_images_from_site(ingredient, []) # scraping first pagination page

if __name__ == "__main__":
    main()