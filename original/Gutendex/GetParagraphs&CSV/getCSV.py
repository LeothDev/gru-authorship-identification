"""
Created on Wed Apr 24 08:52:18 2024

@author: Anji
"""
import csv
import os
import random
import re

path_paragraphs = ""  # All paragraphs
path_final = "../../main/"  # Cleaned, without empty lines, and randomized
paragraphsDir = "../../main/1000_raw_paragraphs_latin-1"  # Folder with txt files of authors


# Util function to rename files in a directory
def rename_files(directory):
    # List all files in the directory
    files = os.listdir(directory)

    # Define a regular expression pattern to match the desired filenames
    pattern = re.compile(r'^final_(.*?)_paragraphs\.txt$')

    # Loop through the files and rename them if they match the pattern
    for filename in files:
        match = pattern.match(filename)
        if match:
            author_name = match.group(1)
            new_name = f"{author_name}.txt"

            # Construct the full old and new file paths
            old_path = os.path.join(directory, filename)
            new_path = os.path.join(directory, new_name)

            # Rename the file
            os.rename(old_path, new_path)
            print(f"Renamed '{old_path}' to '{new_path}'")


# Write all the Paragraphs : Author into .csv table
def writeCSV():
    # print(os.listdir(paragraphsDir))
    with open(f"{path_final}rawCSV.csv", "w", encoding="latin-1", newline="") as file:
        csvw = csv.writer(file)
        csvw.writerow(["Paragraphs", "Author"])
        for _, _, authors in os.walk(paragraphsDir):
            for author in authors:
                author_paragraph = open(paragraphsDir + "/" + author, encoding="latin-1")
                print(author)
                lines = author_paragraph.readlines()
                print(len(lines), author)
                for line in lines:
                    # name = author[:-4]
                    # name = name.replace("+", " ")
                    line = line.replace("\n", "")
                    if line != "\n":
                        csvw.writerow([line, author])
                author_paragraph.close()


# Function to clean CSV from empty entries
def is_empty_row(row):
    return all(not cell.strip() for cell in row)


# Get rid of empty rows using is_empty_row
def removeEmptyRows():
    with open("StartingCSV.csv", mode="r") as og, open(path_final, mode="w", newline="") as filtered:
        csv_reader = csv.reader(og)
        csv_writer = csv.writer(filtered)
        non_empty = []
        for row in csv_reader:
            if not is_empty_row(row):
                non_empty.append(row)
        random.shuffle(non_empty)
        csv_writer.writerows(non_empty)


if __name__ == "__main__":
  pass
