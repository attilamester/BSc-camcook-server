def scrape_default(url):
    print("TODO: Default scraping method")

def scrape_milk(url):
    print("Scraping: " + url)

# ===================================
INGREDIENTS = [{
    'name': 'milk',
    'url': 'https://emag.ro/supermarket/lapte/c?ref=subcat_2_0',
    'method': scrape_milk,
}, {
    'name': 'cheese',
    'url': '',
    'method': scrape_default,
}, {
    'name': 'butter',
    'url': '',
    'method': scrape_default,
},
];


# ===================================

def main():

    for item in INGREDIENTS:
        item["method"](item["url"])



if __name__ == "__main__":
    main()