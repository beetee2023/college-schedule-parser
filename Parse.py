import getpass
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
import html5lib
import bs4
from bs4 import BeautifulSoup


def parse(school, date):
    webpage = scrape(school, date)
    print(webpage)
    # TO-DO

def scrape(school, date):
    loginUrl = school["LoginURL"]
    targetUrl = school["ScheduleURL"] + "?start_date_in=" + date.strftime("%m/%d/%Y")
    print("Scraping: " + targetUrl)

    while True:
        while True:
            netID = input("Enter Net ID: ")
            password = getpass.getpass()
            confirm = input("Are you sure your credentials are correct? y/N: ")
            if confirm.lower() == "y":
                break

        credentials = {
            "UserID": netID,
            "PIN": password,
        }

        print("Scraping: " + targetUrl)
        # Configure firefox for headless scraping
        options = Options()
        options.add_argument("--headless")
        # Log in to schedule webpage
        driver = webdriver.Firefox(options=options)
        driver.get(loginUrl)
        driver.find_element("id", "UserID").send_keys(credentials["UserID"])
        driver.find_element("id", "PIN").send_keys(credentials["PIN"])
        driver.find_element("xpath", "//form[@name='loginform']/p/input").click()
        driver.get(targetUrl)

        # Verify login was successful, then scrape
        if driver.title != "Dalhousie Online: User Login":
            page = driver.page_source
            print("Scrape Successful!")
            driver.close()
            return page
        else :
            print("Invalid credentials. Please try again.")