import requests
from bs4 import BeautifulSoup
import urllib.parse
import sys
import argparse
import json
from pathlib import Path
from collections import defaultdict

def categorize_url(url: str) -> str:
    """Tries to determine the category of a Blender API URL."""
    if "/bpy.ops." in url:
        return "OPERATORS"
    if "/bpy.types." in url:
        return "DATA_TYPES"
    if "/bpy." in url: # Must be after ops and types
        return "CORE_MODULES"
    if "/bmesh." in url:
        return "BMESH_API"
    if "/mathutils." in url or "/bpy_extras." in url:
        return "MATH_AND_EXTRAS"
    if "/freestyle." in url or "/gpu." in url:
        return "RENDERING_GPU"
    if "/info_" in url:
        return "DOCUMENTATION_GUIDES"
    if "/bpy_types_enum_items/" in url:
        return "ENUM_DEFINITIONS"
    # Fallback for remaining modules
    return "SPECIALIZED_MODULES"


def get_all_api_links(start_url: str) -> dict[str, list]:
    # ... (Le début de la fonction reste le même) ...
    try:
        response = requests.get(start_url)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching the URL: {e}", file=sys.stderr)
        return {}
    
    soup = BeautifulSoup(response.content, 'html.parser')
    content_area = soup.find('div', {'role': 'main'}) or soup
    
    categorized_urls = defaultdict(list)
    
    all_links = set()
    for a_tag in content_area.find_all('a', href=True):
        href = a_tag['href']
        if href.endswith('.html') and not href.startswith(('http://', 'https://')):
            full_url = urllib.parse.urljoin(start_url, href)
            all_links.add(full_url)

    irrelevant_pages = ['genindex.html', 'py-modindex.html', 'search.html']
    
    for link in sorted(list(all_links)):
        if not any(irrelevant in link for irrelevant in irrelevant_pages):
            category = categorize_url(link)
            categorized_urls[category].append(link)
            
    return dict(categorized_urls)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape Blender API docs and save categorized URLs to a JSON file.")
    parser.add_argument(
        "-o", "--output",
        required=True, # On rend l'argument obligatoire
        help="Path to the output JSON file (e.g., blender_api_urls.json)."
    )
    args = parser.parse_args()

    blender_api_index = "https://docs.blender.org/api/current/"
    
    print("Scraping and categorizing URLs...", file=sys.stderr)
    categorized_list = get_all_api_links(blender_api_index)
    
    if categorized_list:
        script_dir = Path(__file__).parent
        output_path = script_dir / args.output

        print(f"Writing {sum(len(v) for v in categorized_list.values())} URLs to {output_path}...", file=sys.stderr)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(categorized_list, f, indent=2)
        print("Done.", file=sys.stderr)
