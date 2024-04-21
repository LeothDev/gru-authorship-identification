from top100Authors import authors
from ANSIColorCodes import *

import httpx
import asyncio
import json
import time
import os
import random
import threading

start_time = time.time()


def delFiles():
    path = "GutendexJSON/"
    listFiles = os.listdir(path)
    for file in listFiles:
        if " " in file:
            os.remove(f"{path}{file}")

## EVENT HOOKS ##
async def log_request(request):
    print(f"Request: {request.method} {request.url}")


async def log_response(response):
    request = response.request
    print(f"Response: {request.method} {request.url} - Status {response.status_code}")


async def asyncFetchJSON(client, author):
    url = f"https://gnikdroy.pythonanywhere.com/api/book/?ordering=-downloads&search={author}"
    # print(YELLOW + f"Working with '{url}'..." + RESET)
    try:
        resp = await client.get(url, timeout=None)
        return author, resp.json()
    except httpx.ConnectTimeout as ect:
        return f"Timeout occurred while connecting to {url}"
    except httpx.HTTPError as exc:
        return f"HTTP error occurred: {exc}"


async def mainAsync():
    searchAuthors = [author.replace(" ", "+") for author in authors[:50]]
    async with httpx.AsyncClient() as client:
        print(YELLOW + "Sending requests, wait for them to be fatched...")
        tasks = [asyncFetchJSON(client, author) for author in searchAuthors]
        results = await asyncio.gather(*tasks)
    print(GREEN + "REQUESTS FINISHED!")
    return results


def fetchJSON():
    searchAuthors = [author.replace(" ", "+") for author in authors[:50]]
    # searchAuthors = ["Herman+Melville", "Friedrich+Wilhelm+Nietzsche", "Francis+Scott+Fitzgerald"]
    headers = {"Content-Type": "application/json"}
    path = "GutendexJSON/"

    with httpx.Client(headers=headers) as client:
        for author in searchAuthors:
            if not os.path.isfile(f"{path}{author}.json"):
                with open(f"{path}{author}.json", "w", encoding="utf-8") as f:
                    url = f"https://gnikdroy.pythonanywhere.com/api/book/?ordering=-downloads&search={author}"
                    print(YELLOW + f"Sending request for " + CYAN + f"{url}" + RESET)
                    resp = client.get(url)
                    data = resp.json()
                    json.dump(data, f, ensure_ascii=True, indent=4)
    print(GREEN + "All the contents have been fetched and written!" + RESET)


def getGutendexTxt():
    jsonList = os.listdir("GutendexJSON")

    with open("gutendexTxtLinks.txt", "a+") as f:
        for JSON in jsonList:
            print(YELLOW + f"Checking file '{JSON}...")
            with open(f"GutendexJSON/{JSON}", "r") as f2:
                contentJSON = f2.read()
            parsedData = json.loads(contentJSON)

            resultsList = parsedData["results"]
            f.write(JSON.replace(".json", "") + "\n")
            for book in resultsList:
                resources = book["resources"]
                txt = "\n".join([resource["uri"] for resource in resources if resource["uri"].endswith(".txt")])
                # txt = txt.encode("utf8")
                # author = "\n" + JSON.replace(".json", "") + " | "
                # txt = author.join([resource["uri"] for resource in resources if resource["uri"].endswith(".txt")])
                f.write(f"{txt}" + "\n")
                print(f"'{txt}'" + GREEN + "HAS BEEN WRITTEN IN 'gutendexTxtLinks.txt'" + RESET)

    print(GREEN + "All the .txt links have been extracted!" + RESET)


def reqAndWrite():

    with open("gutendexTxtLinks.txt", "r") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if line:
            if not line.startswith("http"):
                counter = 0
                author = line
            else:
                if counter < 4:
                    print(YELLOW + f"Working with {line}..." + RESET)
                    try:
                        resp = httpx.get(line, timeout=None)
                        content = resp.content.decode("latin-1")
                        counter += 1
                    except (Exception, ):
                        print(RED + f"{line} WAS NOT ACCESSIBLE. Continuing with the next one...")
                        continue
                    if resp.status_code == 200:
                        print(GREEN + "SUCCESSFULL REQUEST!" + RESET)
                        writeBook(author, content)
                else:
                    continue


    print(GREEN + "ALL THE BOOKS HAVE BEEN WRITTEN, ENJOY THE READING!" + RESET)


def writeBook(author, book):
    randomN = random.randint(0, 1000)
    path = f"GutendexBooks/{author}"
    print(f"Writing book N° {randomN} by " + CYAN + f"{author}...")
    with open(f"{path}/{randomN}.txt", "w", encoding="utf-8") as f:
        f.write(book)
    print(GREEN + "I WROTE THE BOOK!")


def makeDirs():
    path = "GutendexJSON"
    # authorDir = f"{path}/{author}"
    booksPath = "GutendexBooks"
    authors = os.listdir(path)
    for author in authors:
        os.makedirs(f"{booksPath}/{author.replace('.json', '')}")


def delete_files_in_folders(root_folder):
    # Walk through all directories and files in the root folder
    for folder, _, files in os.walk(root_folder):
        # Loop through each file in the current folder
        for file in files:
            file_path = os.path.join(folder, file)
            # Delete the file
            os.remove(file_path)
            print(f"Deleted file: {file_path}")


if __name__ == "__main__":
    # writeBooks()
    # delete_files_in_folders("GutendexBooks")
    # reqAndWrite()
    # makeDirs()
    print(MAGENTA + f"--- {time.time() - start_time} seconds ---" + RESET)
