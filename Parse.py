import getpass
import json

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.firefox.options import Options


def parse(school, date):
    csmo = open("Schedule.csmo", "w")
    # Start csmo creation... with hardcoded starter data check. Scuffed but works
    csmo.write("{\"dataCheck\":\"69761aa6-de4c-4013-b455-eb2a91fb2b76\",\"saveVersion\":4,\"schedules\":[{")

    title = input("Enter title, or leave blank for default based on date: ")
    season = "Latest "
    if title == "":
        if school["Hemisphere"] == "N" :
            match date.month :
                case 1 | 2 | 3 | 4 :
                    season = "Winter "
                case 5 | 6 | 7 | 8 :
                    season = "Summer "
                case 9 | 10 | 11 | 12 :
                    season = "Fall "
        else :
            match date.month :
                case 1 | 2 | 3 | 4:
                    season = "Summer "
                case 5 | 6 | 7 | 8:
                    season = "Winter "
                case 9 | 10 | 11 | 12:
                    season = "Spring "
        title = "\"" + season + date.strftime("%Y") + " Course Schedule\""
    csmo.write("\"title\":" + title + ",\"items\":[")

    # Scrape course data
    courses = scrape(school, date)

    # Variable to remove trailing comma
    comma = False
    # Variable to add a unique uid for each entry to allow further customization in the browser
    uid = 0
    # Parse Course Data
    for course in courses:
        if comma :
            csmo.write(",")
        else :
            comma = True
        parser = BeautifulSoup(course, 'html5lib')
        body = parser.find("div", {"class": "pagebodydiv"})
        tables = body.findAll("table", {"class": "datadisplaytable"})
        data = tables[1].find("tbody")
        print("Parsing: " + tables[0].find("caption", {"class": "captiontext"}).text)

        if "Lecture" in data.findAll("tr")[1].findAll("td")[5].text :
            courseType = "Lecture"
        else :
            courseType = "Lab"

        time = data.findAll("tr")[1].findAll("td")[1].text
        if "pm" in time.split("-")[0] and int(time.split("-")[1].split(":")[0]) != 12:
            startHour = int(time.split("-")[0].split(":")[0]) + 12
        else:
            startHour = int(time.split("-")[0].split(":")[0])
        startMinute = int(time.split("-")[0].split(":")[1].split(" ")[0])
        if "pm" in time.split("-")[1] and int(time.split("-")[1].split(":")[0]) != 12:
            endHour = int(time.split("-")[1].split(":")[0]) + 12
        else:
            endHour = int(time.split("-")[1].split(":")[0])
        endMinute = int(time.split("-")[1].split(":")[1].split(" ")[0])

        daysString = data.findAll("tr")[1].findAll("td")[2].text
        days = [False, False, False, False, False]
        for day in daysString:
            match day:
                case "M":
                    days[0] = True
                case "T":
                    days[1] = True
                case "W":
                    days[2] = True
                case "R":
                    days[3] = True
                case "F":
                    days[4] = True

        courseData = {
            "uid" : uid,
            "type" : "Course",
            "title" : tables[0].find("caption", {"class": "captiontext"}).text,
            "meetingTimes" : [{
                "uid" : uid + 1,
                "courseType" : courseType,
                "instructor" : data.findAll("tr")[1].findAll("td")[6].text,
                "location" : data.findAll("tr")[1].findAll("td")[3].text,
                "startHour" : startHour,
                "startMinute" : startMinute,
                "endHour" : endHour,
                "endMinute" : endMinute,
                "days" : {
                    "monday" : days[0],
                    "tuesday" : days[1],
                    "wednesday" : days[2],
                    "thursday" : days[3],
                    "friday" : days[4],
                    "saturday" : False,
                    "sunday" : False,
                }
            }]
        }

        while True :
            colors = json.load(open("colors.json"))
            color = input(
                "Please choose a color for this course, either in hex notation, or type 'help' for some predefined "
                "colors: ")
            match color.lower() :
                case "help" :
                    print("List of default colors:")
                    print(json.dumps(colors))
                case "light blue" :
                    courseData["backgroundColor"] = colors["light blue"]
                    break
                case "dark blue" :
                    courseData["backgroundColor"] = colors["dark blue"]
                    break
                case "light yellow" :
                    courseData["backgroundColor"] = colors["light yellow"]
                    break
                case "dark yellow" :
                    courseData["backgroundColor"] = colors["dark yellow"]
                    break
                case "light red" :
                    courseData["backgroundColor"] = colors["light red"]
                    break
                case "dark red" :
                    courseData["backgroundColor"] = colors["dark red"]
                    break
                case "light orange" :
                    courseData["backgroundColor"] = colors["light orange"]
                    break
                case "dark orange" :
                    courseData["backgroundColor"] = colors["dark orange"]
                    break
                case "light green" :
                    courseData["backgroundColor"] = colors["light green"]
                    break
                case "dark green" :
                    courseData["backgroundColor"] = colors["dark green"]
                    break
                case _ :
                    if color[0] == "#" and color.len() == 7 :
                        courseData["backgroundColor"] = color
                        break
                    else :
                        print("Invalid color. Please try again.")

        csmo.write(json.dumps(courseData))

        # End variable to iterate uid
        uid += 2

    # End csmo creation
    csmo.write("]}],\"currentSchedule\":0}")
    csmo.close()
    print("Schedule complete! Import Schedule.csmo at 'https://gizmoa.com/college-schedule-maker/' to view your schedule.")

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
            courses = set()
            schedule = driver.find_element("class name", "datadisplaytable")
            courseHyperLinks = schedule.find_elements("tag name", "a")
            courseURLs = set()
            for courseHyperLink in courseHyperLinks:
                courseURLs.add(courseHyperLink.get_attribute("href"))

            for courseURL in courseURLs:
                driver.get(courseURL)
                courses.add(driver.page_source)
            print("Scrape Successful!")
            return courses
        except Exception as e:
            print("Error: Invalid credentials. Please try again.")
        finally:
            driver.close()