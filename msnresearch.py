from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://www.msn.com/ja-jp/news")

    page.wait_for_load_state("networkidle")

    print("Page title:", page.title())

    links = page.locator("a").all()

    urls = []

    for l in links:
        href = l.get_attribute("href")
        if (
            href
            and href.startswith("https://www.msn.com/ja-jp/news/")
            and len(href) > len("https://www.msn.com/ja-jp/news/")
        ):
            urls.append(href)

    print("Found news URLs:", urls[:5])

    if urls:
        import random

        url = random.choice(urls)
        page.goto(url)

        page.wait_for_load_state("networkidle")

        paragraphs = page.locator("p").all_text_contents()

        text = "\n".join(paragraphs)

        print("URL:", url)
        print("Text length:", len(text))
        print(text[:500])
    else:
        print("No news URLs found")

    browser.close()
