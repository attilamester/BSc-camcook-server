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

import nosalty
from threadpool_task_executor import execute_paralell

BUILT_IN_SITES = []
# ============================
# Site-specific scrape-methods in separate modules
# Note:
# - ingredient list comes from neural network, so it's in english
# - mapping is needed to site specific language (HU)
# ============================
def init_sites():
    global BUILT_IN_SITES

    if len(BUILT_IN_SITES) == 0:
        BUILT_IN_SITES = [{
            "name": "nosalty",
            "methods": (
                    nosalty.nosalty_site_url_builder,
                    nosalty.nosalty_site_extractor,
                    nosalty.nosalty_recipe_extractor)
        }]
def scrape_generic_recipe_site(site, ingredient_list, lower_r_no, upper_r_no):
    init_sites()
    for item in BUILT_IN_SITES:
        if site == item["name"]:
            return scrape_generic_recipe_site_(
                item["methods"][0],
                item["methods"][1],
                item["methods"][2],
                ingredient_list,
                lower_r_no, upper_r_no)
    else:
        return "Please provide a site from list: " + str(list(map(lambda i: i["name"], BUILT_IN_SITES)))
def scrape_generic_recipe_site_(site_url_builder, site_extractor, recipe_extractor, ingredient_list, lower_r_no = 1, upper_r_no = 10, page_no = 1):
    """
    Wrapper func. for scrape_generic_recipe_site_no_sort
    Only sorts it output. Because other is recursive, 
    this saves overhead of unnecessary sorting when combining result lists of more pages, and sorting only once
    """
    return sorted(
        scrape_generic_recipe_site_no_sort(site_url_builder, site_extractor, recipe_extractor, ingredient_list, lower_r_no, upper_r_no, page_no),
        key = lambda recipe: recipe["title"]
    )
def scrape_generic_recipe_site_no_sort(site_url_builder, site_extractor, recipe_extractor, ingredient_list, lower_r_no = 1, upper_r_no = 10, page_no = 1):
    """
    Fully generic method - no site-specific data is used

    site_url_builder - function returning url of website to scrape, with input data: ingredient_list
    site_extractor   - function returning list of recipe-dom elements of a site
    recipe_extractor - function returning recipe object from recipe-dom element

    page_no - by default, search on first page. If lower/upper indexes are so, that need to traverse to further pages,
              will call itself with page_no++
            - used at url builder: if page_no > 0, gets link from 'Next page' link on original site

    From mobile app - point of view:
    - send back just a fragment of recipes: [lower_r_no, upper_r_no]; ex: [1,5] will send back recipes[0:5]
    - if user clicks "Get more results", execute again, for [upper_r_no, ..)
    """
    if lower_r_no > upper_r_no:
        return []

    url = site_url_builder(ingredient_list, page_no)

    try:
        page = requests.get(url)
    except requests.exceptions.RequestException as e:
        print(e)
        return []

    DOM = BeautifulSoup(page.content, "html.parser")

    dom_recipes = site_extractor(DOM)
    found_on_this_page = len(dom_recipes)
    # !! Sort needed on dom_recipes, because order matters: want to give back from ith. - to jth.

    if upper_r_no <= found_on_this_page:
        """Easiest case: select from recipes from the existing list"""
        return execute_paralell(recipe_extractor, dom_recipes[lower_r_no-1 : upper_r_no])

    if lower_r_no > found_on_this_page:
        """Need to turn to page two, if possible"""
        return scrape_generic_recipe_site_no_sort(
            site_url_builder,
            site_extractor,
            recipe_extractor,
            ingredient_list,
            lower_r_no - found_on_this_page,
            upper_r_no - found_on_this_page,
            page_no + 1
        )
    else:
        """Hardest case: need recipes from this site, and from further sites, too"""
        recipes_from_this_site = execute_paralell(recipe_extractor, dom_recipes[lower_r_no-1 : ])
        recipes_from_next_sites= scrape_generic_recipe_site_no_sort(
            site_url_builder,
            site_extractor,
            recipe_extractor,
            ingredient_list,
            1,
            upper_r_no - found_on_this_page,
            page_no + 1
        )
        return recipes_from_this_site + recipes_from_next_sites


def get_next_page_emag(DOM, sub_pages_visited):
    pagination_list = DOM.find(id="listing-paginator")
    _list = list(pagination_list.select("a[aria-label='Next']"))
    if len(_list) == 1 and (not _list[0]["href"] in sub_pages_visited):
        return _list[0]["href"]
    return ""

if __name__ == "__main__":
    pass
    # recipes = scrape_generic_recipe_site_(
    #     nosalty.nosalty_site_url_builder,
    #     nosalty.nosalty_site_extractor,
    #     nosalty.nosalty_recipe_extractor,
    #     ["milk"],
    #     lower_r_no = 46, upper_r_no = 48, page_no=2)

    # import pprint
    # pp = pprint.PrettyPrinter()
    # for i in range(len(recipes)):
    #     print("========== " + str(i))
    #     pp.pprint(recipes[i])
        

    