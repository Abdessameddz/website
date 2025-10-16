#!/usr/bin/env python3
"""
Web scraper to extract code from a website and save it to a file.
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urljoin, urlparse
import time
import os

def scrape_website(url, output_file="website_code.html"):
    """
    Scrape a website and save all the code to a file.
    
    Args:
        url (str): The URL to scrape
        output_file (str): The output file to save the code to
    """
    try:
        # Set headers to mimic a real browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        print(f"Scraping website: {url}")
        
        # Make the request
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        print(f"Successfully fetched the page (Status: {response.status_code})")
        
        # Get the HTML content
        html_content = response.text
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract different types of code
        extracted_code = {
            'html': str(soup),
            'scripts': [],
            'styles': [],
            'raw_content': html_content
        }
        
        # Extract JavaScript code
        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string:
                extracted_code['scripts'].append({
                    'type': script.get('type', 'text/javascript'),
                    'src': script.get('src', 'inline'),
                    'content': script.string.strip()
                })
        
        # Extract CSS code
        style_tags = soup.find_all('style')
        for style in style_tags:
            if style.string:
                extracted_code['styles'].append({
                    'type': style.get('type', 'text/css'),
                    'content': style.string.strip()
                })
        
        # Also extract external CSS files
        link_tags = soup.find_all('link', rel='stylesheet')
        for link in link_tags:
            href = link.get('href')
            if href:
                extracted_code['styles'].append({
                    'type': 'external',
                    'href': href,
                    'content': 'External stylesheet'
                })
        
        # Save the complete HTML
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # Save structured code data
        json_file = output_file.replace('.html', '_structured.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(extracted_code, f, indent=2, ensure_ascii=False)
        
        # Save individual script files
        scripts_dir = "scripts"
        os.makedirs(scripts_dir, exist_ok=True)
        
        for i, script in enumerate(extracted_code['scripts']):
            if script['src'] == 'inline':
                script_file = f"{scripts_dir}/script_{i+1}.js"
                with open(script_file, 'w', encoding='utf-8') as f:
                    f.write(script['content'])
                print(f"Saved inline script to {script_file}")
        
        # Save individual style files
        styles_dir = "styles"
        os.makedirs(styles_dir, exist_ok=True)
        
        for i, style in enumerate(extracted_code['styles']):
            if style['type'] == 'text/css':
                style_file = f"{styles_dir}/style_{i+1}.css"
                with open(style_file, 'w', encoding='utf-8') as f:
                    f.write(style['content'])
                print(f"Saved inline style to {style_file}")
        
        print(f"\nScraping completed successfully!")
        print(f"Main HTML file saved to: {output_file}")
        print(f"Structured data saved to: {json_file}")
        print(f"Scripts saved to: {scripts_dir}/")
        print(f"Styles saved to: {styles_dir}/")
        
        # Print summary
        print(f"\nSummary:")
        print(f"- Total HTML size: {len(html_content)} characters")
        print(f"- Script tags found: {len(extracted_code['scripts'])}")
        print(f"- Style tags found: {len(extracted_code['styles'])}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the website: {e}")
        return False
    except Exception as e:
        print(f"Error processing the website: {e}")
        return False

if __name__ == "__main__":
    url = "https://app.msool.io/dashboard"
    output_file = "msool_dashboard_code.html"
    
    success = scrape_website(url, output_file)
    
    if success:
        print(f"\nAll code has been successfully extracted and saved!")
    else:
        print(f"\nFailed to extract code from the website.")