# -*- coding: utf-8 -*- 

import requests, sys, os
from bs4 import BeautifulSoup

# Add project root to path to find sibling packages
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# from server import config
config={}
# ============================
# EN - HU ingredient mapping
# ============================
config['INGREDIENTS_EN_HU'] = {
    "milk": "tej", 
    "cheese": "sajt", 
    "butter": "vaj", 
    "yogurt": "joghurt", 
    "broccoli": "brokkoli", 
    "apple": "alma", 
    "banana": "banán",
    "strawberry": "eper"
}

def nosalty_site_url_builder(ingredient_list, page_no = 1):
    """
    May return empty string, if, ex.: requested 3rd. page of nosalty, but only 2 pages are
    """
    url = "http://www.nosalty.hu/mi-van-a-hutodben?"
    
    for i in range(len(ingredient_list)):
        url += "alapanyag[" + str(i) + "]=" + config['INGREDIENTS_EN_HU'][ingredient_list[i]] + "&"
    
    current_page = url
    while page_no > 1:
        current_page = nosalty_get_next_site(current_page)
        page_no -= 1
        if current_page == "":
            break
    return current_page
    
    
def nosalty_get_next_site(url):
    """Scrapes url, and if founds 'Next page' link, returns its link"""

    try:
        base_url = "http://www.nosalty.hu/"
        page = requests.get(url)
        DOM = BeautifulSoup(page.content, "html.parser")
        return base_url + DOM.select("li.pager-next > a")[0]["href"].strip("/")
    except requests.exceptions.RequestException as e:
        print(e)
        return ""
    except Exception as e:
        print(e)
        return ""

def nosalty_site_extractor(DOM):
    return DOM.select("ul.article-list-items > li")

def nosalty_recipe_extractor(result_list, i, dom_recipe):
    """
    Extractor instance - gets executed by a thread from the pool, puts its result in given list at given position
    Returns: none
    Sets the result_list[i] to: scraped data from dom_recipe
    """

    base_url = "http://www.nosalty.hu/"
    
    recipe = {}

    try:
        link = dom_recipe.find("a", class_="img-box-subtitle")
    except Exception:
        link = None
    # Title of recipe
    try:
        recipe["title"] = link.get_text()
    except Exception:
        recipe["title"] = "No title found."
    
    # Source of image
    try:
        recipe["img_src"] = dom_recipe.find("img", class_="imagecache")["src"]
    except Exception:
        recipe["img_src"] = "No image found."
    
    # Missing ingredients
    try:
        recipe["ingredients_missing"] = list(map(lambda node: node.get_text(), dom_recipe.find("div", class_="ez-kell-meg").select("a")))
    except Exception:
        recipe["ingredients_missing"] = []

    # Body of recipe, found on separate site   
    try:
        recipe_link = base_url + link["href"].strip("/")
        page = requests.get(recipe_link)
        dom_recipe = BeautifulSoup(page.content, "html.parser")
    
        # All ingredients
        try:
            recipe["ingredients_all"] = list(map(lambda node: node.get_text(), dom_recipe.find("div", class_="recept-hozzavalok").select("li")))
        except Exception:
            recipe["ingredients_all"] = []
    
        # Steps of preparation
        try:
            recipe["steps"]           = list(map(lambda node: node.get_text().replace("\r", "").replace("\n", ""), dom_recipe.find("div", class_="recept-elkeszites").select("li")))
        except Exception:
            recipe["steps"] = []
        
        # Source of image
        try:
            recipe["img_src"]         = dom_recipe.find("img", class_="imagecache-recept")["src"] # in higher resolution
        except Exception:
            pass    # not recommended code style, but works
    except requests.exceptions.RequestException as e:
        recipe["ingredients_all"] = []
        recipe["steps"] = []
        print(e)
    except Exception as e:
        print(e)

    result_list[i] = recipe
