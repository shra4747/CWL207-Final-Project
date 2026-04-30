#!/usr/bin/env python3

import requests
import csv
import time
import re
from tqdm import tqdm
from get_imdb_id import get_imdb_id
from get_person_imdb_id import get_person_imdb_id

API_URL = "https://db.giitaayan.com/rest/v1/songs"
API_KEY = ""

HEADERS = {
    "apikey": API_KEY,
    "Authorization": f"Bearer {API_KEY}"
}

def parse_person_list(person_string):
    if not person_string:
        return []
    separators = [',', '&', ' and ', '/']
    names = [person_string]
    for sep in separators:
        new_names = []
        for name in names:
            new_names.extend([n.strip() for n in name.split(sep)])
        names = new_names
    return [n for n in names if n]

def fetch_song(isb_number):
    params = {
        "select": "*",
        "isb_number": f"eq.{isb_number}"
    }
    try:
        response = requests.get(API_URL, headers=HEADERS, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data[0] if data else None
    except Exception as e:
        print(f"Error fetching ISB {isb_number}: {e}")
        return None

def process_song(song_data):
    isb = song_data['isb_number']
    movie_name = (song_data.get('album') or '').strip()
    year = (song_data.get('year') or '').strip()
    composer = (song_data.get('composer') or '').strip()
    lyricist = (song_data.get('lyricist') or '').strip()
    singers = (song_data.get('singer') or '').strip()
    song_title = (song_data.get('song_title') or '').strip()
    song_title = song_title.replace('##', '')
    original_movie_name = movie_name

    if movie_name:
        match = re.search(r'[a-zA-Z]+-[Ff]ilm\s*\(([^)]+)\)', movie_name)
        if match:
            movie_name_for_search = match.group(1).strip()
        else:
            movie_name_for_search = movie_name
    else:
        movie_name_for_search = movie_name

    is_non_film = movie_name and ('non-film' in movie_name.lower() or 'non film' in movie_name.lower())

    if is_non_film:
        movie_imdb_id = ''
    elif movie_name_for_search:
        search_query = f"{movie_name_for_search} {year}" if year else movie_name_for_search
        movie_imdb_id, imdb_year = get_imdb_id(search_query, verbose=False)
        if not movie_imdb_id:
            movie_imdb_id = ''
            imdb_year = ''
        else:
            if imdb_year:
                year = str(imdb_year)
    else:
        movie_imdb_id = ''

    composer_names = parse_person_list(composer)
    composer_results = []
    for name in composer_names:
        imdb_id = get_person_imdb_id(name, verbose=False)
        composer_results.append((name, imdb_id if imdb_id else ''))

    lyricist_names = parse_person_list(lyricist)
    lyricist_results = []
    for name in lyricist_names:
        imdb_id = get_person_imdb_id(name, verbose=False)
        lyricist_results.append((name, imdb_id if imdb_id else ''))

    singer_names = parse_person_list(singers)
    singer_results = []
    for name in singer_names:
        imdb_id = get_person_imdb_id(name, verbose=False)
        singer_results.append((name, imdb_id if imdb_id else ''))

    result = {
        'isb': isb,
        'song_title': song_title,
        'movie_name': original_movie_name,
        'year': year,
        'movie_imdb_id': movie_imdb_id,
        'composers': ', '.join([name for name, _ in composer_results]),
        'composers_imdb_ids': ', '.join([id for _, id in composer_results if id]),
        'lyricists': ', '.join([name for name, _ in lyricist_results]),
        'lyricists_imdb_ids': ', '.join([id for _, id in lyricist_results if id]),
        'singers': ', '.join([name for name, _ in singer_results]),
        'singers_imdb_ids': ', '.join([id for _, id in singer_results if id])
    }

    return result

def save_to_csv(result, output_file):
    import os
    fieldnames = ['isb', 'song_title', 'movie_name', 'year', 'movie_imdb_id',
                 'composers', 'composers_imdb_ids',
                 'lyricists', 'lyricists_imdb_ids',
                 'singers', 'singers_imdb_ids']
    file_exists = os.path.exists(output_file)
    with open(output_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(result)

def scrape_all(start_isb, end_isb, output_file):
    print(f"{'='*60}")
    print(f"Giitaayan API Scraper")
    print(f"{'='*60}")
    print(f"Range: ISB {start_isb} to {end_isb}")
    print(f"Output: {output_file}")
    print(f"{'='*60}\n")

    success_count = 0
    skip_count = 0

    with tqdm(total=end_isb - start_isb + 1, desc="Processing songs", unit="song") as pbar:
        for isb in range(start_isb, end_isb + 1):
            song_data = fetch_song(isb)
            if not song_data:
                tqdm.write(f"  ISB {isb}: Not found in API, skipping")
                skip_count += 1
                pbar.update(1)
                continue
            result = process_song(song_data)
            if result:
                save_to_csv(result, output_file)
                success_count += 1
            else:
                skip_count += 1
            pbar.set_postfix({"Success": success_count, "Skipped": skip_count})
            pbar.update(1)
            time.sleep(0.2)

    print(f"\n{'='*60}")
    print(f"Scraping Complete!")
    print(f"{'='*60}")
    print(f"Total processed: {success_count + skip_count}")
    print(f"Successful: {success_count}")
    print(f"Skipped: {skip_count}")
    print(f"Output file: {output_file}")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Usage: python scrape.py <start_isb> <end_isb> <output_csv>")
        sys.exit(1)
    start_isb = int(sys.argv[1])
    end_isb = int(sys.argv[2])
    output_file = sys.argv[3]
    scrape_all(start_isb, end_isb, output_file)
