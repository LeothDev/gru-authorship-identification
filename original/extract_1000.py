"""
Created Mer 22 Mag 2024 17:14
author@ walver
"""
from preprocessingUtils import *

# directory with all the paragraphs of all authors (with paragraph word length 145)
my_dir = 'raw_paragraphs_145'

# directory where 1000 paragraphs for each author will be stored
out_dir = '1000_raw_paragraphs_145'

# extract the first 1000 paragraphs for each author
for el in os.listdir(my_dir):
    extract_1000(f'{my_dir}/{el}', f'{out_dir}/{el}')
