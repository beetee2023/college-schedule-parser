import getpass
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.firefox.options import Options


def parse(school, date):
    csmo = open("Schedule.csmo", "w")
    # Start csmo creation... with hardcoded starter data check. Scuffed but works
    csmo.write("{\"dataCheck\":\"69761aa6-de4c-4013-b455-eb2a91fb2b76\",\"saveVersion\":4,\"schedules\":[{")

    # Scrape course data
    courses = scrape(school, date)
    for course in courses:
        # TO-DO : parse the data
        parser = BeautifulSoup(course, 'html5lib')
        print(parser.prettify())

    # End csmo creation
    csmo.write("}],\"currentSchedule\":0}")
    csmo.close()
    print("Schedule complete! Import at 'https://gizmoa.com/college-schedule-maker/' to view your schedule.")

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
        try:
            courses = list()
            schedule = driver.find_element("class name", "datadisplaytable")
            courseHyperLinks = schedule.find_elements("tag name", "a")
            courseURLs = list()
            for courseHyperLink in courseHyperLinks:
                courseURLs.append(courseHyperLink.get_attribute("href"))

            for courseURL in courseURLs:
                driver.get(courseURL)
                courses.append(driver.page_source)
            print("Scrape Successful!")
            return courses
        except Exception as e:
            print("Error: Invalid credentials. Please try again.")
        finally:
            driver.close()