# -*- coding: utf-8 -*-
"""
Created on Wed Apr 24 08:52:18 2024

@author: User
"""
import csv
import os
import random

path_paragraphs = 'C:/Users/User/Documents/uni docs/ailab proj/paragraphstest.csv' #all paragraphs
path_final = 'C:/Users/User/Documents/uni docs/ailab proj/filtered.csv' #cleaned, without empty lines, and randomized
paragraphs = "C:/Users/User/Documents/uni docs/ailab proj/test/b" #folder with txt files of authors

#function to clean csv from empty entries
def is_empty_row(row):
    return all(not cell.strip() for cell in row)

#get paragraphs from txt files
with open(path_paragraphs, mode="w") as file:
    csvw = csv.writer(file)
    for dirpath, dirnames, authors in os.walk(paragraphs):
        for author in authors:
            author_paragraph = open(paragraphs + "/" + author)
            lines = author_paragraph.readlines()
            for line in lines:
                name = author[:-4]
                name = name.replace("+", " ")
                line = line.replace("\n", "")
                if line != "":
                    csvw.writerow([name, line])
            author_paragraph.close()

#get rid of empty rows using is_empty_row
with open(path_paragraphs, mode="r") as og, open(path_final, mode="w", newline="") as filtered:
    csv_reader = csv.reader(og)
    csv_writer = csv.writer(filtered)
    non_empty = []
    for row in csv_reader:
        if not is_empty_row(row):
            non_empty.append(row)
    random.shuffle(non_empty)
    csv_writer.writerows(non_empty)