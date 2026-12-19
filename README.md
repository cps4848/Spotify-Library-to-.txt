# SaveSpotifyLibrary.py

Saves your Spotify playlists and liked songs to text files.

## Dependencies

### macOS / Linux

###### NOTE: If you are using NixOS, see below.

See poetry's [install instructions](https://python-poetry.org/docs/#installing-with-the-official-installer).

##### Install dependencies

```sh
poetry install
```

### NixOS

This repository only supports flakes. Either allow the `.envrc` (`direnv allow`) or use `nix develop`.

## Usage

#### Setup environment variables

```sh
cp .env.example .env
```

Edit the newly created `.env` file with your favorite editor. You must set your username, Spotify client ID, and Spotify client secret. Optionally, you may set the directory to store the playlists.

#### Run the program

```sh
poetry run ./SaveSpotifyLibrary.py            # playlists and liked songs
poetry run ./SaveSpotifyLibrary.py playlists  # playlists only
poetry run ./SaveSpotifyLibrary.py liked      # liked songs only
```

The first run prints a Spotify link. Open it, approve access, then paste the URL you land on (it starts with `https://google.com/`) back into the terminal. `https://google.com/` must be listed as a redirect URI in your Spotify app settings.

Playlists go to `playlists/`, one file each, and liked songs to `liked-songs.txt`. Running it again adds new playlist files instead of replacing old ones. Playlists Spotify won't let the app read are skipped and listed at the end.

Execution may take a few minutes if you have a lot of playlists.
