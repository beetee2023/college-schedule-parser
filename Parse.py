import getpass
import requests
import html5lib
import bs4
from bs4 import BeautifulSoup

def parse(school, date):
    webpage = scrape(school, date)
    # TO-DO

def scrape(school, date):
    loginUrl = school["LoginURL"]
    targetUrl = school["ScheduleURL"] + "?start_date_in=" + date.strftime("%m/%d/%Y")
    print("Scraping: " + targetUrl)
    # Obtain credentials to scrape web schedule
    while True:
        session = requests.Session()
        while True:
            netID = input("Enter Net ID: ")
            password = getpass.getpass()
            confirm = input("Are you sure your credentials are correct? y/N: ")
            if confirm.lower() == "y":
                break

        credentials = {
            "sid": netID,
            "PIN": password,
        }

        # TO-FIX
        # login = session.post(loginUrl, data=credentials)
        # response = session.get(targetUrl)
        # return response.text