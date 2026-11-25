"""
Created Sab 25 Mag 2024 16:04
author@ walver
"""
import os

from preprocessingUtils import *

# directory where to store final paragraphs (variants are specified in the if statement)
out_dir = 'raw_paragraphs'

# directory with authors directories
books_dir = 'Books'

for author in os.listdir(books_dir):

    # join different books from same author together
    text = join_books(author, books_dir)

    # arrange the text in paragraphs (length is default)
    strings_list = text_split(text)

    # specify the out directory in case there are not enough lines
    if len(strings_list) >= 1000:
        out = f'{out_dir}_145/{author}.txt'
    else:
        out = f'not_enough_raw_145/{author}.txt'

    # write paragraphs in lines
    final_write(strings_list, out)


