"""
Created on Wed Apr 24 08:52:18 2024

@author: User
"""
import csv
import os

path_paragraphs = 'C:/Users/User/Documents/uni docs/ailab proj/paragraphs.csv' # csv with all paragraphs
paragraphs = "C:/Users/User/Documents/uni docs/ailab proj/test/b" #folder with txt files of all authors

#get paragraphs from txt files
with open(path_paragraphs, mode="w", newline=("")) as file:
    csvw = csv.writer(file) #create csv writer
    for dirpath, dirnames, authors in os.walk(paragraphs):
        for author in authors:
            author_paragraph = open(paragraphs + "/" + author)
            lines = author_paragraph.readlines()
            for line in lines:
                line = line.replace("\n", "")
                if line != "\n":
                    csvw.writerow([line, author])
