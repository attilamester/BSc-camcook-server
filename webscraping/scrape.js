var scrape_default = () => {
    console.log("TODO: Default scraping method");
}

var scrape_milk = (url) => {
    request_site_content(url, () => {});
}

function request_site_content(url, callback) {
    $.getJSON(url, function(data){
        console.log(data);
    });
    $.ajax({
        dataType: "jsonp",
        url: url,
        data: {},
        success: () => {}
      });
}

// ====================================

var INGREDIENTS = [{
        name: 'milk',
        url: 'https://www.emag.ro/supermarket/lapte/c?ref=subcat_2_0',
        method: scrape_milk,
    }, {
        name: 'cheese',
        url: '',
        method: scrape_default,
    }, {
        name: 'butter',
        url: '',
        method: scrape_default,
    },
];

// ====================================
function scrape() {
    INGREDIENTS.forEach(ingredient => {
        console.log("=== Scraping: " + ingredient.name + "===");
        ingredient.method(ingredient.url);
    });
}

$(document).ready(function() {
    alert("Scraper ready, more info in console");    
    scrape();
});

