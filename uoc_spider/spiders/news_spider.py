import scrapy

class UocNewsSpider(scrapy.Spider):
    name = "uoc_news"
    # We use a slightly different URL that is often cleaner for scraping
    start_urls = ['https://science.cmb.ac.lk/']

    def parse(self, response):
        print(f"--> Visiting: {response.url}")

        # Try to find links using multiple common patterns
        # Pattern 1: Standard WordPress H2 titles
        article_links = response.css('h2.entry-title a::attr(href)').getall()
        
        # Pattern 2: If H2 failed, try generic links inside news blocks
        if not article_links:
             article_links = response.css('.news-item a::attr(href)').getall()

        # Pattern 3: Fallback - Get generic article links
        if not article_links:
             article_links = response.css('article a::attr(href)').getall()

        print(f"--> Found {len(article_links)} articles.")

        for link in article_links:
            yield response.follow(link, callback=self.parse_article)

        # Pagination: Find the "Next" button
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_article(self, response):
        # Extract Title (Try H1, if not found try H2)
        title = response.css('h1.entry-title::text').get() or response.css('h1::text').get()
        
        # Extract Content (Get all paragraph text)
        content_list = response.css('div.entry-content p::text').getall()
        # Fallback if entry-content is missing
        if not content_list:
            content_list = response.css('p::text').getall()
            
        content = " ".join(content_list).strip()

        # Only save if we found text
        if title and len(content) > 50:
            print(f"--> Scraping: {title[:30]}...")
            yield {
                'title': title,
                'content': content[:2000], # Save first 2000 chars
                'url': response.url
            }