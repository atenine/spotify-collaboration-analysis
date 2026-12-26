import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import pandas as pd
import os
from pathlib import Path
from dotenv import load_dotenv


def main():
    load_dotenv(Path(__file__).with_name('.env'))
    spotify_id = os.getenv('SPOTIFY_CLIENT_ID')
    spotify_secret = os.getenv('SPOTIFY_CLIENT_SECRET')

    sp = spotipy.Spotify(
        client_credentials_manager=SpotifyClientCredentials(
            spotify_id,
            spotify_secret
            )
        )

    # gets 'categories', what spotify calls genres
    limit = 44
    num_done = 0
    names = []
    ids = []
    urls = []
    while limit > 0:
        num_to_get = min(50, limit)
        featured = sp.categories(limit=num_to_get, offset=num_done)

        featured = featured['categories']

        # here we ignore some non-genre categories
        ignore_ids = {'toplists',
                        'blackhistorymonth',
                        'decades',
                        'focus',
                        'mood',
                        'anime',
                        'sleep',
                        'workout',
                        'thirdparty',
                        'popculture',
                        'comedy',
                        'regionalmexican',
                        'dinner',
                        'student',
                        'sessions',
                        'travel'
                    }
        for i in featured['items']:
            if i['id'] not in ignore_ids:
                urls.append(i['href'])
                ids.append(i['id'])
                names.append(i['name'])

        num_done += num_to_get
        limit -= num_to_get

    categoryFrame = pd.DataFrame({'category_name': names,
                                    'category_id': ids,
                                    'url': urls
                                })
    print(categoryFrame)

    playlist_names = []
    playlist_ids = []
    playlist_tracks = []
    playlist_category = []
    all_tracks = set() # this must be a set to avoid duplicates of songs

    for i in range(len(ids)):

        print(ids[i])
        playlist = sp.category_playlists(ids[i], limit=50)

        if playlist is not None:
            playlists = playlist['playlists']

            for j in playlists['items']:

                if 'name' in j.keys():
                    playlist_names.append(j['name'])
                    playlist_ids.append(j['id'])
                    playlist_category.append(names[i])

                    tracks = sp.playlist_tracks(j['id'],
                                    fields='items(track(name,artists(name),album(release_date),popularity, duration_ms))')
                    print(j['name'])
                    tracks = tracks['items']
                    print(type(tracks))
                    # print(tracks)

                    this_tracks = []
                    track_artists = []

                    for track in tracks:

                        tup = None      
                        if track['track'] is not None and track['track']['artists'] is not None:
                            num_artists = len(track['track']['artists'])
                            artist_set = set()
                            
                            for k in range(num_artists):
                                artist_set.add(track['track']['artists'][k]['name'])

                            track_name = track['track']['name']
                            genre_name = names[i]
                            release_date = track['track']['album']['release_date']
                            popularity = track['track']['popularity']
                            duration = track['track']['duration_ms']

                            track_artists.append(artist_set)
                            this_tracks.append(track_name)

                            print(artist_set, track_name, release_date, popularity, duration)
                            # sorts artist_set alphabetically so that it can be hashed without possibility of having duplicates
                            sorted_artist_tuple = tuple(sorted(tuple(artist_set)))
                            tup = (track_name, sorted_artist_tuple, genre_name, release_date, popularity, duration) # tuple with form (name, artist set, genre, release date, popularity, duration)
                            this_tracks.append(tup)

                        if tup is not None:
                            all_tracks.add(tup)

                    playlist_tracks.append(this_tracks)

    playlistFrame = pd.DataFrame({'playlist_names': playlist_names,
                                    'playlist_ids': playlist_ids,
                                    'tracks': playlist_tracks
                                })
    print(playlistFrame)

    track_name = []
    track_artists = []
    track_genre = []
    track_release_date = []
    track_popularity = []
    track_durations = []

    for track in all_tracks:
        track_name.append(track[0])
        track_artists.append(track[1])
        track_genre.append(track[2])
        track_release_date.append(track[3])
        track_popularity.append(track[4])
        track_durations.append(track[5])

    trackFrame = pd.DataFrame({'track_names': track_name,
                                'track_artists': track_artists,
                                'track_genree': track_genre,
                                'track_release_date': track_release_date,
                                'track_popularity': track_popularity,
                                'track_durations': track_durations})
    print(trackFrame)
    print(len(all_tracks))

    trackFrame.to_csv('data.csv')



if __name__ == '__main__':
    main()
