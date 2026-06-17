import os
from bs4 import BeautifulSoup
import requests
import re
from urllib.parse import urljoin, urlparse

#target URL and headers
url = "https://www.groveandgrotto.com/collections/tumbled-and-rough-stones-1?page=1"

#normalize names
def normalize_name(name):
    name = name.lower()
    #removes common variations, update as needed
    junk_words = r'\(.*piece\)|small|medium|large|rough|oval stone|stone'
    name = re.sub(junk_words, '', name)

    #cleanup spaces
    name = name.strip()
    name = re.sub(r'\s+', '_', name) # Replaces spaces with underscores (e.g., "black_obsidian")

    return name



#create folder to save images
base_folder = "crystal_collection"
os.makedirs(base_folder, exist_ok=True)

response = requests.get(url)
soup = BeautifulSoup(response.text, "html.parser")
crystals = soup.find_all("div", class_="card card--card card--media color-background-2 gradient")
#print(crystals)

for crystal in crystals:
    try:
        anchor = crystal.find("a", class_="full-unstyled-link")
        if anchor:
            raw_name = anchor.text.strip()

            #clean name early
            clean_folder_name = normalize_name(raw_name)

            #build folder path
            crystal_folder = os.path.join("crystals", clean_folder_name)
            os.makedirs(crystal_folder, exist_ok=True)

            #get image url
            img_tag = crystal.find('img')
            if not img_tag:
                print(f"No image found for {raw_name}, skipping.")
                continue

            img_url = img_tag.get("src") or img_tag.get('data-src')
            #handle relative urls by combining with base site url
            full_img_url = urljoin(url, img_url)

            #extract and sanitize filename to prevent overwrites
            parsed_url = urlparse(full_img_url)
            img_filename = os.path.basename(parsed_url.path)

            #falback for messy filenames
            if not img_filename or not img_filename.endswith(('.jpg', '.jpeg', '.png', '.webp')):
                img_filename = f"{clean_folder_name}_{id(crystal)}.jpg"

            #combine subfolder with path and filename
            final_filepath = os.path.join(crystal_folder, img_filename)

            #download and save
            img_data = requests.get(full_img_url).content
            with open(final_filepath, 'wb') as handler:
                handler.write(img_data)

            print(f"Saved: '{raw_name}' -> {final_filepath}")

    except Exception as e:
        print(f"skipped due to error {e}")