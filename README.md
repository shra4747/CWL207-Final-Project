# CWL207 Coding Group Project

This project scrapes song and movie data from [Giitaayan](https://new.giitaayan.com/showlyrics?isb=) for ISB numbers 1-3500 and 10001-15602 (since ISBs from 3500 to 10000 don't exist).  
It gathers information about each song and the associated movie, and attempts to obtain IMDb IDs for both movies and people (e.g., singers, composers, lyricists) if they exist.

Refer to `group_members.txt` for all group members' names and NetIDs.

Key Features:

- Fetches data using Giitaayan's internal REST API for all valid ISB numbers.
- Looks up IMDb IDs for movies and contributors via IMDb's autocomplete suggestion API (no IMDb API key needed).
- No external web scraping tools (like Selenium) are needed; the script relies on API calls and lightweight Python libraries for speed and reliability.
