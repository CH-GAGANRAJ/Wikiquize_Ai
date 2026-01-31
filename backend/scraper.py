import requests
from bs4 import BeautifulSoup
import re

def scrape_wikipedia(url: str):
    """
    Scrapes a Wikipedia article to extract the title, 
    main body content, and section headings.
    """
    try:
        # 1. Fetch the page
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # 2. Extract Title
        title = soup.find(id="firstHeading").get_text().strip()

        # 3. Extract Main Content
        content_div = soup.find(id="mw-content-text")
        
        # Removeing unwanted elements like reference links [1], citations, and tables
        for unwanted in content_div.find_all(['sup', 'table', 'div.printfooter', 'div.mw-editsection']):
            unwanted.decompose()

        paragraphs = content_div.find_all('p')
          
        # combining the first 10-15 paragraphs to stay within LLM token limits 
        full_text = ""
        for p in paragraphs:
            text = p.get_text().strip()
            if len(text) > 100:  # Ignore tiny fragments
                full_text += text + "\n\n"
            if len(full_text) > 8000:
                break

        # 4. Extract Section Headings
        sections = []
        for h2 in content_div.find_all('h2'):
            section_title = h2.get_text().replace('[edit]', '').strip()
            if section_title not in ["Contents", "References", "External links", "See also", "Notes"]:
                sections.append(section_title)

        return {
            "title": title,
            "text": full_text.strip(),
            "sections": sections[:8]
        }

    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None

# --- Quick Test ---
if __name__ == "__main__":
    test_url = "https://en.wikipedia.org/wiki/Alan_Turing"
    data = scrape_wikipedia(test_url)
    if data:
        print(f"Title: {data['title']}")
        print(f"Sections: {data['sections']}")
        print(f"Text Preview: {data['text'][:200]}...")