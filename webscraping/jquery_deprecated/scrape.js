var scrape_default = () => {
    console.log("TODO: Default scraping method");
}

var do_nothing = () => {};

var scrape_milk = (url) => {
    request_site_content(url, do_nothing);
}

function request_site_content(url, callback) {
    // this anyorigin site solves the same-origin-policy issue
    //$.getJSON('http://anyorigin.com/go?url=' + url + '&callback=?', function(data) {
    //    console.log(data);
    //});
       
    // var a = $.ajax({
    //     url: url,
    //     dataType: "jsonp",
    //     crossDomain: true,
    //     data: {},
    //     success: function(data) {
    //         //console.log(data);
    //         console.log("na");
    //     },
    //     error: function($xhr) {
    //         console.log($xhr);
    //     }
    // });
    // console.log(a);
}

// ====================================

var INGREDIENTS = [{
        name: 'milk',
        url: 'https://emag.ro/supermarket/lapte/c?ref=subcat_2_0',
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

