from Project_Methods import *
import igraph
import PIL
import pandas as pd
import statistics
import matplotlib.pyplot as plt

def main():
    # adds the output folder path and imports the dataframe
    outFolder = 'outImages/'
    df = pd.read_csv('data.csv')

    # runs methods on the songs published between 1980 and 1990
    df80s = between_times(df, 19800000, 19900000)
    plot_artists(df80s, outFolder + '80sArtists', (3000, 3000), 10)
    print(artist_stats(df80s, outFolder + '80s'))

    # runs methods on the songs published between 1990 and 2000 
    df90s = between_times(df, 19900000, 20000000)
    plot_artists(df90s, outFolder + '90sArtists', (3000, 3000), 10)
    print(artist_stats(df90s, outFolder + '90s'))

    # runs methods on the songs published between 2000 and 2010
    df00s = between_times(df, 20000000, 20100000)
    plot_artists(df00s, outFolder + '00sArtists', (3000, 3000), 10)
    print(artist_stats(df00s, outFolder + '00s'))

    # runs methods on the songs published between 2010 and 2020
    df10s = between_times(df, 20100000, 20200000)
    plot_artists(df10s, outFolder + '10sArtists', (3000, 3000), 10)
    print(artist_stats(df10s, outFolder + '10s'))

    # runs the methods for songs published in each year in the years 2011-2019
    for i in range(10):
        dfis = between_times(df, 20100000, 20100000 + (i * 10000))
        plot_artists(dfis, outFolder + '201' + str(i) + 's', (3000, 3000), 10)
        print(artist_stats(dfis, outFolder + '201' + str(i) + 's'))
    
    # runs methods on the entire dataset
    plot_artists(df, outFolder + 'allArtists')
    print(artist_stats(df, outFolder + 'allStats.png'))

    pass

def plot_artists(data, path_name, img_dimensions = (7000, 7000), v_size = 10):
    """
    Plots the artists in the passed dataframe with their color
    corresponding to their most frequently published genre
    """
    name = path_name.split('/')[1]
    print('Beginning network creation for ' + name)
    # retrieves data from the passed dataframe
    artists_colabs_dict = artists_colabs(data)
    artists = list(artists_colabs_dict.keys())
    genre = artists_genres(data)
    num_artists = len(artists)

    # assigns an index to each artist
    artist_indices = {}
    for i in range(len(artists)):
        artist_indices[artists[i]] = i
    
    # sets up variables that will be assigned later
    g = igraph.Graph()
    g.add_vertices(num_artists)

    edges = []
    weights = []

    vertex_colors = []
    category_dict = {}
    num_cats_seen = 0

    # iterates through artist collaborations
    for this_artist in artists_colabs_dict:
        artist_index = artist_indices[this_artist]

        # this block deals with adding the genres to each node
        out = []
        for c in genre[this_artist]:
            if c not in category_dict:
                category_dict[c] = num_cats_seen
                num_cats_seen += 1
            out.append((category_dict[c], genre[this_artist][c]))
        vertex_colors.append(sorted(tuple(out), key = lambda k: k[1], reverse = True))

        # this block adds edges where they should exist and also assign weights
        colabs = artists_colabs_dict[this_artist]
        for colab_artist in colabs:
            other_index = artist_indices[colab_artist]
            if other_index > artist_index:
                edges.append((artist_index, other_index))
                weights.append(float(colabs[colab_artist]))
    
    # creates the palette that will be used to color the genres
    num_genres = len(category_dict)
    pal = igraph.ClusterColoringPalette(num_genres)

    # adds edges and weights
    g.add_edges(edges)
    g.es['weight'] = weights
    # uses the distributed recursive layout to layout the graph
    layout = g.layout_drl()


    # sets up the visual style of the graph
    visual_style = {}
    visual_style["layout"] = layout
    visual_style["bbox"] = img_dimensions
    visual_style["margin"] = 17
    visual_style["edge_curved"] = True
    visual_style["edge_width"] = [0.1 + (0.1 * int(i)) for i in g.es['weight']]
    visual_style["vertex_size"] = [v_size + ((v_size / 20) * int(i)) for i in g.degree()]
    visual_style["vertex_color"] = [pal.get(i[0][0]) for i in vertex_colors]
    igraph.plot(g, path_name + '.png', **visual_style)
    print('igraph: exported graph for ' + name)

    #deals with the legend 
    gen = []
    col = []
    for genre in category_dict:
        gen.append(genre)
        col.append(pal.get(category_dict[genre]))
    
    
    gen = [[i] for i in gen]
    col = [[i] for i in col]
    plt.figure(figsize=(2, 7))
    plt.table(gen, col, loc='upper center')
    plt.axis('off')
    plt.savefig(path_name + 'legend.png')
    plt.close()
    print('plt: exported legend for ' + name)

    plt.figure(figsize=(50,50))
    net = plt.imread(path_name + '.png')
    plt.imshow(net)
    plt.title('Network for ' + name + ' Collaborations', fontsize=50)
    plt.axis('off')
    plt.savefig(path_name + '.png')
    print('plt: overwrote ' + path_name + '.png')
    plt.close()
    return


def artist_stats(data, path_name):
    # imports the needed data
    artists_colabs_dict = artists_colabs(data)

    # finds the number of collaborations for each artist
    artist_num_colabs = []
    for artist in artists_colabs_dict:
        colabs = len(artists_colabs_dict[artist])
        artist_num_colabs.append(colabs)

    # finds various statistics on the data
    mean_colabs = statistics.mean(artist_num_colabs)
    st_dev_colabs = statistics.stdev(artist_num_colabs)
    min_colabs = min(artist_num_colabs)
    max_colabs = max(artist_num_colabs)

    legend_string = ''
    legend_string += 'Mean collaborations: ' + str(mean_colabs)
    legend_string += '\nStandard Deviation of number of Collaborations: ' + str(st_dev_colabs)
    legend_string += '\nMinimum Collaborations: ' + str(min_colabs)
    legend_string += '\nMaximum Collaborations: ' + str(max_colabs)

    # customizes and outputs the plot
    plt.figure(figsize=(9,5))
    plt.hist(artist_num_colabs)
    plt.yscale("log")
    plt.title('Number of ' + path_name.split('/')[1] + ' Artists vs. Number of Collaborative Works')
    plt.xlabel('Number of Collaborative Works')
    plt.ylabel('Number of Artists')
    plt.legend([legend_string])
    plt.savefig(path_name + 'stats.png')
    plt.close()

    # returns the calculated statistics
    return [mean_colabs, st_dev_colabs, min_colabs, max_colabs]

if __name__ == '__main__':
    main()