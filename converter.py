'''Name: Ana Maria Bermeo Ortiz
Matriculation number: 25-731-985'''
######################################################
import argparse
import random
import logging 
import json
from collections import Counter
import heapq #claude suggested using priority queues :) 
#also consulted: https://www.geeksforgeeks.org/python/heap-queue-or-heapq-in-python/
import tracemalloc
from lxml import etree

logging.basicConfig(level=logging.INFO)

def clean_text(text):
    '''This function handles any errors of the text values in the jsonl that can be hard to parse to
    xml, like \r and \n. Additionally, if the text field is empty it adds a placeholder 'Trisha Pytas'.
    This function returns a string usable for XML parsing'''
    if text is None:
        return 'Trisha Pytas' #if there is nothing on the value of the jsonl, just write as a placeholder Trisha Pytas (listening to just trish rn)
    return str(text).replace('\r\n', ' ').replace('\r', ' ').replace('\n', ' ') #handling the annoying \r and \n

def writer(xf, data):
    '''Helper function that takes an xf lxml node and a parsed jsonl to accomodate them in an xml
    file.'''
    release_date = data['Release Date']
    with xf.element('song'):
        title = etree.Element('title')
        title.text = clean_text(data['song'])
        xf.write(title)
                            
        artists = etree.Element("Artist")
        artists.text = clean_text(data["Artist(s)"])
        xf.write(artists)
                            
        texts = etree.Element("text")
        texts.text = clean_text(data["text"])
        xf.write(texts)
                            
        emotion = etree.Element('emotion')
        emotion.text = clean_text(data["emotion"])
        xf.write(emotion)
                            
        length = etree.Element('Length')
        length.text = clean_text(data["Length"])
        xf.write(length)
                            
        popularity = etree.Element('Popularity')
        popularity.text = clean_text(data["Popularity"])
        xf.write(popularity)
                            
        genres = etree.Element('Genre')
        genres.text = clean_text(data['Genre']) 
        xf.write(genres)
                            
        positiveness = etree.Element('Positiveness')
        positiveness.text = clean_text(data['Positiveness'])
        xf.write(positiveness)
                            
        album = etree.Element('album')
        album.text = clean_text(data["Album"])
        xf.write(album)
        similar_songs = etree.Element('similar_songs')
        #Look on Json: "Similar Songs":[{"Similar Artist 1":"Problem,Bad Lucc","Similar Song 1":"Get on It","Similarity Score":0.9892432212},{"Similar Artist 2":"Public Enemy","Similar Song 2":"Race Against Time","Similarity Score":0.987662728},{"Similar Artist 3":"Big Bad Bosses","Similar Song 3":"The Raid","Similarity Score":0.9844895969}]
        song1 = etree.SubElement(similar_songs, 'song1', {
            'rating': str(data['Similar Songs'][0]['Similarity Score']),
            'title': clean_text(data['Similar Songs'][0]["Similar Song 1"]),
            'artist': clean_text(data['Similar Songs'][0]["Similar Artist 1"])
            })
        song2 = etree.SubElement(similar_songs, 'song2', {
            'rating': str(data['Similar Songs'][1]['Similarity Score']),
            'title': clean_text(data['Similar Songs'][1]["Similar Song 2"]),
            'artist': clean_text(data['Similar Songs'][1]["Similar Artist 2"])
            })
        song3 = etree.SubElement(similar_songs, 'song3', {
            'rating': str(data['Similar Songs'][2]['Similarity Score']),
            'title': clean_text(data['Similar Songs'][2]["Similar Song 3"]),
            'artist': clean_text(data['Similar Songs'][2]["Similar Artist 3"])
            })
        xf.write(similar_songs)
                        
        date = etree.Element('date', { #<date year="2013" month="4" day="29"/>
            'year': release_date[:4],
            'month': release_date[5:7],
            'day': release_date[8:]
            })
        xf.write(date)

#@profile
def reservoir_sampling(filename, train_file, test_file, n):
    # k/i
    # k = reservoir size
    # i current song index
    reservoir = []
    i = 0  
    with open(filename, 'r', encoding='utf-8') as file:
        with etree.xmlfile(train_file, encoding='utf-8') as train_xf:
            with etree.xmlfile(test_file, encoding='utf-8') as test_xf:
                train_xf.write_declaration()
                test_xf.write_declaration()
                processed = 0
                written_train = 0
                written_test = 0
                with train_xf.element('spotify_wrapped'):
                    with test_xf.element('spotify_wrapped'):
                        for line in file:
                            try:
                                data = json.loads(line)
                                release_date = data['Release Date']
                                if release_date and release_date[:4].isdigit() and int(release_date[:4]) >= 2000:
                                    i += 1
                                    processed += 1
                                    if len(reservoir) < n: #number of items in the reservoir 
                                        reservoir.append(line) #appending the raw jsonl line so that the reseroir algorith can be applied :)
                                    else:
                                        random_n = random.randint(0, i) #random number between 0 and i 
                                        if random_n < n:
                                            ded_line = reservoir[random_n]  
                                            reservoir[random_n] = line
                                            writer(train_xf, json.loads(ded_line))
                                            written_train += 1
                                            #write ded_line to train file 
                            
                                        else:
                                        #write current line to train file 
                                            writer(train_xf, data)
                                            written_train += 1
                            except json.JSONDecodeError as e:
                                print(f"Error parsing line: {line}")
                                print(e)
                            except KeyError as e: #claude suggested I add this exception
                                print(f"Missing field in line: {e}")
                            except ValueError as e: #claude suggested I add this exception
                                print(f"Bad value in line: {e}")
                        for line in reservoir:
                            writer(test_xf, json.loads(line))
                            written_test += 1    
                logging.info(f"Processed {processed} songs from file {filename}")     
                logging.info(f"Written {written_test} songs to file {test_file}") 
                logging.info(f"Written {written_train} songs to file {train_file}")              
                            
#@profile
#This is the original function used in part A, I reused some parts to make the writer() function
# def jsonl_to_xml(filename, outfile):
#     '''This function opens a JSON L file and makes sure that no encoding erros exist
#     This returns an xml file with all the lines of the jasonl parsed'''
#     with open(filename, 'r', encoding='utf-8') as file:
#         with etree.xmlfile(outfile, encoding='utf-8') as xf: #always place utf-8 (for windows users (me :c))
#             xf.write_declaration()
#             with xf.element('spotify_wrapped'):
#                 processed = 0  # counts every line read
#                 written = 0 
#                 for line in file: 
#                     try:
#                         data = json.loads(line) # Parse each line as JSON
#                         processed += 1
#                         release_date = data['Release Date']
#                         if release_date and release_date[:4].isdigit() and int(release_date[:4]) >= 2000: # Filter only the dictionaries that have a release date after 1999
#                             written += 1
#                             with xf.element('song'): #building root element of the small tree
#                                 title = etree.Element('title')
#                                 title.text = clean_text(data['song'])
#                                 xf.write(title)
                            
#                                 artists = etree.Element("Artist")
#                                 artists.text = clean_text(data["Artist(s)"])
#                                 xf.write(artists)
                            
#                                 texts = etree.Element("text")
#                                 texts.text = clean_text(data["text"])
#                                 xf.write(texts)
                            
#                                 emotion = etree.Element('emotion')
#                                 emotion.text = clean_text(data["emotion"])
#                                 xf.write(emotion)
                            
#                                 length = etree.Element('Length')
#                                 length.text = clean_text(data["Length"])
#                                 xf.write(length)
                            
#                                 popularity = etree.Element('Popularity')
#                                 popularity.text = clean_text(data["Popularity"])
#                                 xf.write(popularity)
                            
#                                 genres = etree.Element('Genre')
#                                 genres.text = clean_text(data['Genre']) 
#                                 xf.write(genres)
                            
#                                 positiveness = etree.Element('Positiveness')
#                                 positiveness.text = clean_text(data['Positiveness'])
#                                 xf.write(positiveness)
                            
#                                 album = etree.Element('album')
#                                 album.text = clean_text(data["Album"])
#                                 xf.write(album)
                                
#                                 similar_songs = etree.Element('similar_songs')
#                                 #Look on Json: "Similar Songs":[{"Similar Artist 1":"Problem,Bad Lucc","Similar Song 1":"Get on It","Similarity Score":0.9892432212},{"Similar Artist 2":"Public Enemy","Similar Song 2":"Race Against Time","Similarity Score":0.987662728},{"Similar Artist 3":"Big Bad Bosses","Similar Song 3":"The Raid","Similarity Score":0.9844895969}]
#                                 song1 = etree.SubElement(similar_songs, 'song1', {
#                                     'rating': str(data['Similar Songs'][0]['Similarity Score']),
#                                     'title': clean_text(data['Similar Songs'][0]["Similar Song 1"]),
#                                     'artist': clean_text(data['Similar Songs'][0]["Similar Artist 1"])
#                                     })
#                                 song2 = etree.SubElement(similar_songs, 'song2', {
#                                     'rating': str(data['Similar Songs'][1]['Similarity Score']),
#                                     'title': clean_text(data['Similar Songs'][1]["Similar Song 2"]),
#                                     'artist': clean_text(data['Similar Songs'][1]["Similar Artist 2"])
#                                     })
#                                 song3 = etree.SubElement(similar_songs, 'song3', {
#                                     'rating': str(data['Similar Songs'][2]['Similarity Score']),
#                                     'title': clean_text(data['Similar Songs'][2]["Similar Song 3"]),
#                                     'artist': clean_text(data['Similar Songs'][2]["Similar Artist 3"])
#                                     })
#                                 xf.write(similar_songs)
                        
#                                 date = etree.Element('date', { #<date year="2013" month="4" day="29"/>
#                                 'year': release_date[:4],
#                                 'month': release_date[5:7],
#                                 'day': release_date[8:]
#                                 })
#                                 xf.write(date)
                    
#                     except json.JSONDecodeError as e:
#                         print(f"Error parsing line: {line}")
#                         print(e)
#                     except KeyError as e: #claude suggested I add this exception
#                         print(f"Missing field in line: {e}")
#                     except ValueError as e: #claude suggested I add this exception
#                         print(f"Bad value in line: {e}")
            
#                 logging.info(f"Processed {processed} songs from file {filename}")
#                 logging.info(f"Written {written} songs to {outfile}")
        
#@profile        
def get_stats(xml_data):
    '''This function takes the xml file and produces top-5 statistics of the xml given in the parameter. 
    the output is a .json file with the follwoing dataset structure: 
    data = {
    'most popular songs': Top 5 most popular songs [socore, title],
    'artists with the most releases': Top 5 artists with most songs [artist, number of songs],
    'genres by number of songs': Top 5 genres with most songs [genre, number of songs],
    'longest songs': Top 5 long songs [seconds, title],
    'positive songs': Top 5 positive songs [positiveness score, title]
    } 
    '''
    
    artist_counts = Counter()
    genre_counts = Counter()
    
    top_popularities = []
    top_lengths = []
    top_positivities = []
        
    for ignore, element in etree.iterparse(xml_data, tag='song'): #this is the line that consumes more memory ._. 
        title = element.find('title').text
        popularity = int(element.find('Popularity').text)
        heapq.heappush(top_popularities, (popularity, title)) #adding an element to the priority queue
        if len(top_popularities) > 5: #we gotta keep the queues max 5 tuples or the memory will spike :(
            heapq.heappop(top_popularities) #if it goes past 5 remove the smallest 6th element
            
        length_str = element.find('Length').text   # "03:47"
        length = int(length_str[:2])*60 + int(length_str[3:]) #converting everything to seconds to be able to compare xd 
        heapq.heappush(top_lengths, (length, title))
        if len(top_lengths) > 5:
            heapq.heappop(top_lengths)
            
        positiveness = int(element.find('Positiveness').text)
        heapq.heappush(top_positivities, (positiveness, title))
        if len(top_positivities) > 5:
            heapq.heappop(top_positivities)
        
        genre = element.find('Genre').text
        artist = element.find('Artist').text
        artist_counts[artist] += 1
        genre_counts[genre] += 1
        
        element.clear() #freeing memory 
        while element.getprevious() is not None:
            del element.getparent()[0] #deleting already used nodes 
    
    data = {
    'most popular songs': sorted(top_popularities, reverse=True),
    'artists with the most releases': artist_counts.most_common(5),
    'genres by number of songs': genre_counts.most_common(5),
    'longest songs': sorted(top_lengths, reverse=True),
    'positive songs': sorted(top_positivities, reverse=True)
    }  
    with open('spotify_wrapped_stats.json', 'w') as json_file:
        json.dump(data, json_file, indent=4)
    


def main():
    #bash call part A: python converter.py --json_file spotify_large.jsonl --xml <your_filename.xml>
    #bash call part B: python converter.py --json_file spotify_large.jsonl --xml_train train.xml --xml_test test.xml --n 3000

    '''This is a main function that incorporates the CLI for the user to give the jsonl file, and name 
    the resulting XML file. Additionlally this also calls the get stats function to produce the json file
    with the top 5 statistics from the resulting xml
    '''
    parser = argparse.ArgumentParser(description="parse jsonl to xml")
    parser.add_argument('--json_file', type=str, help='upload a jsonl file type')
    parser.add_argument('--xml_train', type=str, help='write the name of the xml file for training') #comment for part A 
    parser.add_argument('--xml_test', type=str, help='write the name of the xml file for testing') #comment for part A
    # parser.add_argument('--xml', type=str, help='write the name of the xml file') #uncomment for part A
    parser.add_argument('--n', type=int, help='number of items in the resevoir') #comment for part A
    args = parser.parse_args()
    tracemalloc.start()
    # jsonl_to_xml(args.json_file, args.xml) #uncomment to use only for part A :)
    reservoir_sampling(args.json_file, args.xml_train, args.xml_test, args.n) #comment for using part A
    c, p = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    logging.info(f"reservoir - current: {c/1024**2:.2f} MB, peak: {p/1024**2:.2f} MB")
    tracemalloc.start()
    get_stats(args.xml_train)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    logging.info(f"get_stats - current: {current/1024**2:.2f} MB, peak: {peak/1024**2:.2f} MB")


if __name__ == '__main__':
    main()