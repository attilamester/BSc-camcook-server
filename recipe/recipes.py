# HU
# http://www.nosalty.hu/mi-van-a-hutodben?alapanyag[0]=tej


# EN

# https://www.allrecipes.com/search/results/?ingIncl=milk,butter,cheese&sort=re

# http://www.myrecipes.com/search?f[0]=tm_ingredient_name%3Amilk%7Cbutter%7Ccheese f[0]:tm_ingredient_name:milk|butter|cheese
# http://www.myrecipes.com/search?f[0]=tm_ingredient_name%3AButter%7CCheese%7CButter%7Cmilk

# http://www.foodwise.com.au/?s=milk

import requests
import os, shutil, sys
from bs4 import BeautifulSoup

# ============================
# EN - HU ingredient mapping
# ============================
INGREDIENTS_EN_HU = {
    "milk": "tej", "cheese": "sajt", "butter": "vaj"
}

# ============================
# Site-specific scrape-methods
# Note:
# - ingredient list comes from neural network, so it's in english
# - mapping is needed to site specific language (HU)
# ============================
def scrape_nosalty(ingredient_list, lower_r_index, upper_r_index):
    """
    Scrape nosalty: send request with given ingredient list, parse result
    From mobile app - point of view:
    - send back just a fragment of recipes: [lower_r_index, upper_r_index)
    - if user clicks "Get more results", execute again, for [upper_r_index, ..)
    """

    url = "http://www.nosalty.hu/mi-van-a-hutodben?"
    for i in range(len(ingredient_list)):
        url += "alapanyag[" + str(i) + "]=" + INGREDIENTS_EN_HU[ingredient_list[i]] + "&"

    try:
        page = requests.get(url)
    except requests.exceptions.RequestException as e:
        print("Error: -------------")
        print(e)
        return []

    DOM = BeautifulSoup(page.content, "html.parser")
    recipes = list(map(scrape_nosalty_recipe_item, DOM.select("ul.article-list-items > li")[0:5]))
    print (recipes)
    print (len(recipes))
    # images = list(map(lambda pr: list(pr.select("img")), products))
    # return list(map(lambda img: img[0]["src"] if len(img) == 1 else "", images))
def scrape_nosalty_recipe_item(dom_li):
    base_url = "http://www.nosalty.hu/"

    title   = dom_li.select("a.img-box-subtitle")[0].get_text()
    img_src = dom_li.select("a.article-img-link > img")[0]["src"]
    missing_ingredients = list(map(lambda node: node.get_text(), dom_li.select("div.ez-kell-meg li > a")))

    recipe_link = base_url + dom_li.select("a.img-box-subtitle")[0]["href"].strip("/")
    
    try:
        page = requests.get(recipe_link)
        dom_recipe = BeautifulSoup(page.content, "html.parser")
        
        ingredients = list(map(lambda node: node.get_text(), dom_recipe.select("div.dont-print div.recept-hozzavalok li")))
        steps =           list(map(lambda node: node.get_text(), dom_recipe.select("div.recept-elkeszites li")))

    except requests.exceptions.RequestException as e:
        print("Error: -------------")
        print(e)

    return {
        'title': title,
        'img_src': img_src, 
        'missing': missing_ingredients,
        'ingredients': ingredients, 
        'steps': steps }

def get_next_page_emag(DOM, sub_pages_visited):
    pagination_list = DOM.find(id="listing-paginator")
    _list = list(pagination_list.select("a[aria-label='Next']"))
    if len(_list) == 1 and (not _list[0]["href"] in sub_pages_visited):
        return _list[0]["href"]
    return ""

if __name__ == "__main__":
    scrape_nosalty(["milk"])
    print ("=== Recipe scraper ===")