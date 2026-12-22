def modified_track_artists(data):
    """
    Takes in a pandas dataframe.

    Returns another dataframe with the 'track_artists' column changed to lists of artists
    """
    temp = data.copy()
    temp['track_artists'] = temp['track_artists'].apply(lambda name: name.replace(')', ''))
    temp['track_artists'] = temp['track_artists'].apply(lambda name: name.replace('(', ''))
    temp['track_artists'] = temp['track_artists'].apply(lambda name: name.replace('\'', ''))
    temp['track_artists'] = temp['track_artists'].apply(lambda name: name.split(','))
    return temp


def artists_genres(data):
    """
    Takes in a pandas dataframe with the column 'track_artists'.

    Returns a dictionary, where the keys are artist names, and the value is a
    dict of associated genres and their strengths.
    """
    temp = modified_track_artists(data)
    artists = []
    for artist in temp['track_artists']:
      artists.extend(artist)

    storage = dict.fromkeys(artists)
    for index, row in temp.iterrows():
        for artist in row['track_artists']:
            if storage[artist] == None:
                storage[artist] = {}
            if row['track_genree'] not in storage[artist]:
                storage[artist][row['track_genree']] = 0
            storage[artist][row['track_genree']] += 1
    del storage['']

    return storage


def artists_colabs(data):
    """
    Takes in a pandas dataframe with the column 'track_artists'.

    Returns a dictionary, where the keys are artist's names, and the values
    are dictionaries. The dictionaries have colaborating artist names as keys,
    and number of times they colaborated as values.
    """
    temp = modified_track_artists(data)
    artists = []
    for artist in temp['track_artists']:
      artists.extend(artist)

    colabs = dict.fromkeys(artists)
    for index, row in temp.iterrows():
        for artist in row['track_artists']:
            if colabs[artist] == None:
                colabs[artist] = dict()
            for colab in row['track_artists']:
                if colab != artist:
                    if colab not in colabs[artist]:
                        colabs[artist][colab] = 0
                    colabs[artist][colab] += 1
            if '' in colabs[artist]:
                del colabs[artist]['']
    del colabs['']

    return colabs


def between_times(data, start, stop):
    """
    Takes in a pandas dataframe, data, and two integers representing times,
    start and stop.

    Returns a section of the dataframe between the two times (both inclusive).
    The start and stop dates should be formated as one integer, with the year
    as the first 4 characters, the month as the next 2 and then the last 2 are
    the day. If you do not want to specify a day or month, put 0s in those
    spaces.
    """
    between = data.copy()
    between['track_release_date'] = between['track_release_date'].apply(lambda date: date.replace('-', ''))
    between['track_release_date'] = between['track_release_date'].apply(lambda date: int(date))
    between['track_release_date'] = between['track_release_date'].apply(lambda x: x * 10000 if (x < 10000) else x)

    start_filter = between['track_release_date'] >= start
    stop_filter = between['track_release_date'] <= stop
    between = between[start_filter & stop_filter]
    return between