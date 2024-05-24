"""
Created Gio 23 Mag 2024 17:06
author@ walver
"""
import os
from nltk.corpus import stopwords
import random
from contextlib import suppress


def remove_stopwords(text):
    """
    Takes as input a string and returns a list of all the words in the string with stopwords removed.
    :param text: string
    :return: filtered text
    """
    stop_words = set(stopwords.words('english'))
    word_tokens = text.split()
    filtered_text = [word for word in word_tokens if word not in stop_words]
    return filtered_text


def clean_book(filename) -> str:
    """
    Removes punctuation and numbers from a txt file
    :param filename: txt file
    :return: string with the whole text polished
    """
    res = ''
    with open(filename, 'r') as f:
        for char in f.read():
            if char.lower() in 'abcdefghijklmnopqrstuvwxyz' or char == " " or char in 'àèòé':
                res += char
            elif char in '1234567890':
                res += '#'
            elif char == "-" or char == '\n' or char == '—':
                res += " "
            else:
                res += " "
    return res


def wordize(author: dir) -> list:
    """
    Takes as input books from a single author, removes punctuation characters and returns a list of
    all the words with the stopwords removed.
    :param author: books directory
    :return: calls function remove_stopwords on the string of all words of author's books
    """
    res = ''
    books = os.listdir(f'Books/{author}')
    for book in books:
        res += clean_book(f'Books/{author}/{book}')
    return remove_stopwords(res)


def join_paragraphs(wordlist: list, low=200, high=800):
    """
    Takes as input a list of strings and arranges it creating lists of strings whose length in characters is randomly
    between low and high
    :param wordlist: list of strings
    :param low: shortest line
    :param high: longest line
    :return: res: a list of string with variable length between low and high
    """
    res = []
    length = random.randint(low, high)
    temp = ''
    for word in wordlist:
        if len(temp) >= length:
            res.append(temp)
            temp = ''
            length = random.randint(low, high)
        else:
            temp += word + " "
    return res


def final_write(paragraphs: list, out):
    """
    Writes the strings in paragraphs into out filename
    :param paragraphs: list of strings
    :param out: file
    :return: None
    """
    with open(out, 'w') as f:
        for line in paragraphs:
            f.write(line)
            f.write('\n')


def extract_1000(filename, out):
    """
    extracts the first 1000 lines from filename txt file and writes them into out.
    :param filename: file
    :param out: file
    :return: None
    """
    with open(filename, 'r') as f:
        with open(out, 'w') as fh:
            fh.writelines(f.readlines()[:1000])


def padding(filename, out, n=182, pad='antani'):
    """
    Reads filename txt and writes all the lines into out padding them so that all the lines are long n words.
    :param filename: file
    :param out: file
    :param n: line length
    :param pad: word to use to pad lines until line length is reached
    :return: None
    """
    with open(filename, 'r') as f:
        new_lines = []
        lines = f.readlines()
        for line in lines:
            words = line.split()
            while len(words) < n:
                words.append(pad)
            string = " ".join(words) + '\n'
            new_lines.append(string)
    with open(out, 'w') as fh:
        fh.writelines(new_lines)
