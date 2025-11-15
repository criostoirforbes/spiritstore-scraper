import scrapy
import json
from parsel import Selector
from ..items import SpiritItem
from ..itemloaders import SpiritLoader


class SpiritAjaxSpider(scrapy.Spider):
    name = "spirit_ajax"
    base_url = "https://spiritstore.co.uk/spirits-liqueurs?infinite=true&page={}"

    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "CONCURRENT_REQUESTS": 1,
        "DOWNLOAD_DELAY": 1,
    }

    headers = {
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Referer": "https://spiritstore.co.uk/spirits-liqueurs",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    }

    def start_requests(self):
        yield scrapy.Request(
            self.base_url.format(1),
            headers=self.headers,
            callback=self.parse,
            meta={"page": 1}
        )

    def parse(self, response):
        page = response.meta["page"]

        # Parse JSON response
        try:
            data = json.loads(response.text)
            html_fragment = data.get("productlist", "")
        except json.JSONDecodeError:
            self.logger.warning(f"Page {page}: JSON decode failed, using raw HTML")
            html_fragment = response.text

        selector = Selector(text=html_fragment)
        products = selector.xpath(
            '//li[contains(@class, "item")]//div[contains(@class, "item-area")]'
        )

        if not products:
            self.logger.info(f"No more products found after page {page}. Stopping.")
            return

        for product in products:
            loader = SpiritLoader(item=SpiritItem(), selector=product)
            loader.add_xpath("name", './/h2[contains(@class,"product-name")]//a/text()')
            loader.add_xpath("price", './/span[contains(@class,"price")]//text()')
            loader.add_xpath("image", './/img/@data-src')  # lazy images first
            loader.add_xpath("image", './/img/@src')       # fallback
            loader.add_xpath("link", './/h2[contains(@class,"product-name")]//a/@href')
            loader.add_value("page", page)

            yield loader.load_item()

        next_page = page + 1
        yield scrapy.Request(
            self.base_url.format(next_page),
            headers=self.headers,
            callback=self.parse,
            meta={"page": next_page}
        )
