import requests
from bs4 import BeautifulSoup

from recipe_api import INGREDIENTS_EN_HU

def nosalty_site_url_builder(ingredient_list):
    url = "http://www.nosalty.hu/mi-van-a-hutodben?"
    
    for i in range(len(ingredient_list)):
        url += "alapanyag[" + str(i) + "]=" + INGREDIENTS_EN_HU[ingredient_list[i]] + "&"
    
    return url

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

    # Title of recipe
    try:
        recipe["title"] = dom_recipe.select("a.img-box-subtitle")[0].get_text()
    except Exception:
        recipe["title"] = "No title found."
    
    # Source of image
    try:
        recipe["img_src"] = dom_recipe.select("a.article-img-link > img")[0]["src"]
    except Exception:
        recipe["img_src"] = "No image found."
    
    # Missing ingredients
    try:
        recipe["ingredients_missing"] = list(map(lambda node: node.get_text(), dom_recipe.select("div.ez-kell-meg li > a")))
    except Exception:
        recipe["ingredients_missing"] = []

    # Body of recipe, found on separate site   
    try:
        recipe_link = base_url + dom_recipe.select("a.img-box-subtitle")[0]["href"].strip("/")
        page = requests.get(recipe_link)
        dom_recipe = BeautifulSoup(page.content, "html.parser")
    
        # All ingredients
        try:
            recipe["ingredients_all"] = list(map(lambda node: node.get_text(), dom_recipe.select("div.dont-print div.recept-hozzavalok li")))
        except Exception:
            recipe["ingredients_all"] = []
    
        # Steps of preparation
        try:
            recipe["steps"]           = list(map(lambda node: node.get_text(), dom_recipe.select("div.recept-elkeszites li")))
        except Exception:
            recipe["steps"] = []
        
        # Source of image
        try:
            recipe["img_src"]         = dom_recipe.select("img.imagecache-recept")[0]["src"] # in higher resolution
        except Exception:
            pass    # not recommended code style, but works
    except requests.exceptions.RequestException as e:
        recipe["ingredients_all"] = []
        recipe["steps"] = []
        print(e)
    except Exception as e:
        print(e)

    result_list[i] = recipe
