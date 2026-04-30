#!/usr/bin/env python3

import urllib.request
import urllib.parse
import json

def get_imdb_id(movie_name, verbose=True):
    first_letter = movie_name[0].lower()
    query = urllib.parse.quote(movie_name.lower())
    url = f"https://v2.sg.media-imdb.com/suggestion/{first_letter}/{query}.json"
    try:
        if verbose:
            print(f"Looking up IMDb info for '{movie_name}'...")
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
        if not data or 'd' not in data or not data['d']:
            if verbose:
                print("No results found.")
            return None, None
        results = [r for r in data['d'] if 'id' in r and r['id'].startswith('tt')]
        if not results:
            if verbose:
                print("No movie results found.")
            return None, None
        top = results[0]
        imdb_id = top['id']
        imdb_year = top.get('y', '')
        if verbose:
            print()
            print("Top result:")
            print("Title:", top.get('l', 'N/A'))
            print("Year:", top.get('y', 'N/A'))
            print("Type:", top.get('q', 'N/A'))
            print("IMDb ID:", imdb_id)
            print("IMDb URL: https://www.imdb.com/title/{}/".format(imdb_id))
            if top.get('s'):
                print("Stars:", top['s'])
            if top.get('i') and top['i'].get('imageUrl'):
                print("Poster:", top['i']['imageUrl'])
            if len(results) > 1:
                print()
                print("Other matches:")
                for i, r in enumerate(results[1:6], 2):
                    print(f"{i}. {r.get('l', 'N/A')} ({r.get('y', 'N/A')}) - {r.get('id', 'N/A')}")
        return imdb_id, imdb_year
    except urllib.error.HTTPError as e:
        if verbose:
            print(f"HTTP Error: {e.code} - {e.reason}")
        return None, None
    except urllib.error.URLError as e:
        if verbose:
            print(f"URL Error: {e.reason}")
        return None, None
    except Exception as e:
        if verbose:
            print(f"Error: {e}")
        return None, None

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Please provide a movie name (e.g. python get_imdb_id.py The Matrix)")
        sys.exit(1)
    movie_name = ' '.join(sys.argv[1:])
    imdb_id, imdb_year = get_imdb_id(movie_name)
    if imdb_id:
        print()
        print(f"✓ Success! IMDb ID: {imdb_id}, Year: {imdb_year}")
