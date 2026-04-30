#!/usr/bin/env python3

import urllib.request
import urllib.parse
import json

def get_person_imdb_id(person_name, verbose=True):
    first_letter = person_name[0].lower()
    query = urllib.parse.quote(person_name.lower())
    url = f"https://v2.sg.media-imdb.com/suggestion/{first_letter}/{query}.json"

    try:
        if verbose:
            print(f"Searching for '{person_name}'...")

        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))

        if not data or 'd' not in data or not data['d']:
            if verbose:
                print("No results found.")
            return None

        results = [r for r in data['d'] if 'id' in r and r['id'].startswith('nm')]

        if not results:
            if verbose:
                print("No person results found.")
            return None

        top_result = results[0]
        imdb_id = top_result['id']

        if verbose:
            print("\nTop result:")
            print(f"Name: {top_result.get('l', 'N/A')}")
            print(f"IMDb ID: {imdb_id}")
            print(f"IMDb URL: https://www.imdb.com/name/{imdb_id}/")

            if top_result.get('s'):
                print(f"Known for: {top_result['s']}")

            if top_result.get('i') and top_result['i'].get('imageUrl'):
                print(f"Photo: {top_result['i']['imageUrl']}")

            if len(results) > 1:
                print("\nOther matches:")
                for i, result in enumerate(results[1:6], 2):
                    known_for = result.get('s', 'N/A')
                    print(f"{i}. {result.get('l', 'N/A')} - {result.get('id', 'N/A')} ({known_for})")

        return imdb_id

    except urllib.error.HTTPError as e:
        if verbose:
            print(f"HTTP Error: {e.code} - {e.reason}")
        return None
    except urllib.error.URLError as e:
        if verbose:
            print(f"URL Error: {e.reason}")
        return None
    except Exception as e:
        if verbose:
            print(f"Error: {e}")
        return None

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python get_person_imdb_id.py <person_name>")
        sys.exit(1)

    person_name = ' '.join(sys.argv[1:])
    imdb_id = get_person_imdb_id(person_name)

    if imdb_id:
        print(f"\n✓ Success! IMDb ID: {imdb_id}")
