#!/usr/bin/env python3
"""Save your Spotify playlists and liked songs to text files."""

import argparse
import os
import sys
from pathlib import Path

import spotipy
from dotenv import load_dotenv
from slugify import slugify
from spotipy.oauth2 import SpotifyOAuth, SpotifyOauthError
from tqdm import tqdm

SCOPE = "playlist-read-private user-library-read"
REDIRECT_URI = "http://127.0.0.1:8888/callback"
LIKED_SONGS_FILE = "liked-songs.txt"


def all_items(spotify, page):
    while page:
        yield from page["items"]
        page = spotify.next(page) if page["next"] else None


def format_track(entry):
    track = (entry or {}).get("track")
    if not track:
        return None
    artists = ", ".join(artist["name"] or "" for artist in track.get("artists", []))
    return f" - {track['name']} - {artists}\n"


def write_tracks(output_file, entries):
    for entry in entries:
        line = format_track(entry)
        if line:
            output_file.write(line)


def new_playlist_path(directory, name):
    stem = slugify(name) or "blank"
    while (directory / f"{stem}.txt").exists():
        stem += "1"
    return directory / f"{stem}.txt"


def save_playlists(spotify, directory):
    directory.mkdir(parents=True, exist_ok=True)
    playlists = [p for p in all_items(spotify, spotify.current_user_playlists(limit=50)) if p]
    skipped = []
    for playlist in tqdm(playlists, desc="Saving playlists"):
        try:
            entries = list(all_items(spotify, spotify.playlist_items(
                playlist["id"],
                limit=100,
                fields="next,items(track(artists(name),name))",
                additional_types=("track",),
            )))
        except spotipy.SpotifyException as error:
            if error.http_status not in (403, 404):
                raise
            skipped.append(playlist["name"])
            continue
        with open(new_playlist_path(directory, playlist["name"]), "x", encoding="utf-8") as output_file:
            output_file.write(f"{playlist['name']}:\n")
            write_tracks(output_file, entries)
    print(f"Saved {len(playlists) - len(skipped)} playlists to {directory}/")
    if skipped:
        print(f"Spotify refused access to {len(skipped)}: {', '.join(skipped)}")


def save_liked_songs(spotify, path):
    page = spotify.current_user_saved_tracks(limit=50)
    with open(path, "w", encoding="utf-8") as output_file:
        write_tracks(output_file, tqdm(
            all_items(spotify, page), total=page["total"], desc="Saving liked songs"))
    print(f"Saved liked songs to {path}")


def require_env(name):
    value = os.getenv(name)
    if not value:
        sys.exit(f"missing required environment variable: {name}")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", nargs="?", choices=["all", "playlists", "liked"], default="all")
    what = parser.parse_args().what

    load_dotenv()
    spotify = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=require_env("SPOTIFY_CLIENT_ID"),
        client_secret=require_env("SPOTIFY_CLIENT_SECRET"),
        redirect_uri=REDIRECT_URI,
        scope=SCOPE,
        username=require_env("SPOTIFY_USERNAME"),
    ))

    try:
        if what in ("all", "playlists"):
            save_playlists(spotify, Path(os.getenv("PLAYLIST_DIRECTORY") or "playlists"))
        if what in ("all", "liked"):
            save_liked_songs(spotify, Path(LIKED_SONGS_FILE))
    except SpotifyOauthError as error:
        sys.exit(f"Spotify login failed: {error}")


if __name__ == "__main__":
    main()
