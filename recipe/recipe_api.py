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
from threadpool_task_executor import execute_paralell
import nosalty

# ============================
# EN - HU ingredient mapping
# ============================
INGREDIENTS_EN_HU = {
    "milk": "tej", "cheese": "sajt", "butter": "vaj"
}

# ============================
# Site-specific scrape-methods in separate modules
# Note:
# - ingredient list comes from neural network, so it's in english
# - mapping is needed to site specific language (HU)
# ============================
def scrape_generic_recipe_site(site_url_builder, site_extractor, recipe_extractor, ingredient_list, lower_r_index = 0, upper_r_index = 10):
    """
    Fully generic method - no site-specific data is used

    site_url_builder - function returning url of website to scrape, with input data: ingredient_list
    site_extractor   - function returning list of recipe-dom elements of a site
    recipe_extractor - function returning recipe object from recipe-dom element

    From mobile app - point of view:
    - send back just a fragment of recipes: [lower_r_index, upper_r_index)
    - if user clicks "Get more results", execute again, for [upper_r_index, ..)
    """

    url = site_url_builder(ingredient_list)

    try:
        page = requests.get(url)
    except requests.exceptions.RequestException as e:
        print(e)
        return []

    DOM = BeautifulSoup(page.content, "html.parser")

    dom_recipes = site_extractor(DOM)

    # !! Sort needed on dom_recipes, because order matters: want to give back from ith. - to jth.

    if upper_r_index < len(dom_recipes):
        """Easiest case: select from recipes from the existing list"""
        return sorted(execute_paralell(recipe_extractor, dom_recipes[lower_r_index:upper_r_index]), key = lambda recipe: recipe["title"])

    if upper_r_index >= len(dom_recipes):
        """Need to turn to page two, if possible"""
        return []


def get_next_page_emag(DOM, sub_pages_visited):
    pagination_list = DOM.find(id="listing-paginator")
    _list = list(pagination_list.select("a[aria-label='Next']"))
    if len(_list) == 1 and (not _list[0]["href"] in sub_pages_visited):
        return _list[0]["href"]
    return ""

if __name__ == "__main__":
    
    recipes = scrape_generic_recipe_site(
        nosalty.nosalty_site_url_builder,
        nosalty.nosalty_site_extractor,
        nosalty.nosalty_recipe_extractor,
        ["milk"])

    print(recipes)

    