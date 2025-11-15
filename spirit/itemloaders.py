from itemloaders.processors import TakeFirst, MapCompose
from scrapy.loader import ItemLoader

def clean_price(value):
    if value:
        return value.replace("£", "").replace(",", "").strip()
    return None

class SpiritLoader(ItemLoader):
    default_output_processor = TakeFirst()

    name_in = MapCompose(str.strip)
    price_in = MapCompose(str.strip, clean_price)
    link_in = MapCompose(str.strip)
    image_in = MapCompose(str.strip)
