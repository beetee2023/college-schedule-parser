"""
Schedule parsing module for university course schedules.
"""

import datetime
import getpass
import json
import logging
from pathlib import Path
from typing import Dict, Any, Set, Optional

from bs4 import BeautifulSoup
from selenium import webdriver
import geckodriver_autoinstaller
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException, NoSuchElementException

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScheduleParser:
    """Handles parsing of university schedules and converting to .csmo format."""

    def __init__(self, colors_file: str = "colors.json"):
        self.colors_file = Path(colors_file)
        self.colors = self._load_colors()

    def _load_colors(self) -> Dict[str, str]:
        """Load color configurations from the JSON file."""
        try:
            with open(self.colors_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Colors file {self.colors_file} not found. Using defaults.")
            return {
                "light blue": "#ADD8E6",
                "dark blue": "#000080",
                "light yellow": "#FFFFE0",
                "dark yellow": "#FFD700",
                "light red": "#FFB6C1",
                "dark red": "#8B0000",
                "light orange": "#FFE4B5",
                "dark orange": "#FF8C00",
                "light green": "#90EE90",
                "dark green": "#006400"
            }
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing colors file: {e}")
            return {}

    def _determine_season(self, date: datetime.date, hemisphere: str) -> str:
        """Determine season based on date and hemisphere."""
        month = date.month

        if hemisphere.upper() == "N":  # Northern Hemisphere
            if month in [1, 2, 3, 4]:
                return "Winter"
            elif month in [5, 6, 7, 8]:
                return "Summer"
            else:  # 9, 10, 11, 12
                return "Fall"
        else:  # Southern Hemisphere
            if month in [1, 2, 3, 4]:
                return "Summer"
            elif month in [5, 6, 7, 8]:
                return "Winter"
            else:  # 9, 10, 11, 12
                return "Spring"

    def _get_title(self, school: Dict[str, Any], date: datetime.date) -> str:
        """Get schedule title from user input or generate default."""
        title = input("Enter title, or leave blank for default based on date: ").strip()

        if not title:
            season = self._determine_season(date, school.get("Hemisphere", "N"))
            title = f"{season} {date.year} Course Schedule"

        return f'"{title}"'

    def _parse_time(self, time_str: str) -> tuple[int, int, int, int]:
        """Parse time string into start and end hours/minutes."""
        try:
            start_time, end_time = time_str.split("-")

            # Parse start time
            start_parts = start_time.strip().split(":")
            start_hour = int(start_parts[0])
            start_minute = int(start_parts[1].split()[0])

            # Convert to 24-hour format if PM
            if "pm" in start_time.lower() and start_hour != 12:
                start_hour += 12
            elif "am" in start_time.lower() and start_hour == 12:
                start_hour = 0

            # Parse end time
            end_parts = end_time.strip().split(":")
            end_hour = int(end_parts[0])
            end_minute = int(end_parts[1].split()[0])

            # Convert to 24-hour format if PM
            if "pm" in end_time.lower() and end_hour != 12:
                end_hour += 12
            elif "am" in end_time.lower() and end_hour == 12:
                end_hour = 0

            return start_hour, start_minute, end_hour, end_minute
        except (ValueError, IndexError) as e:
            logger.error(f"Error parsing time '{time_str}': {e}")
            return 0, 0, 0, 0

    def _parse_days(self, days_str: str) -> Dict[str, bool]:
        """Parse days string into boolean dictionary."""
        day_mapping = {
            "M": "monday",
            "T": "tuesday",
            "W": "wednesday",
            "R": "thursday",
            "F": "friday"
        }

        days = {
            "monday": False,
            "tuesday": False,
            "wednesday": False,
            "thursday": False,
            "friday": False,
            "saturday": False,
            "sunday": False
        }

        for char in days_str:
            if char in day_mapping:
                days[day_mapping[char]] = True

        return days

    def _get_course_color(self, course_title: str) -> str | None:
        """Get color for course from user input."""
        while True:
            color = input(
                f"Please choose a color for '{course_title}', "
                "either in hex notation, or type 'help' for predefined colors: "
            ).strip()

            if color.lower() == 'help':
                print("Available colors:")
                for name, hex_code in self.colors.items():
                    print(f"  {name}: {hex_code}")
                continue

            # Check if it's a predefined color
            if color.lower() in self.colors:
                return self.colors[color.lower()]

            # Check if it's a valid hex color
            if color.startswith('#') and len(color) == 7:
                try:
                    int(color[1:], 16)  # Validate hex
                    return color
                except ValueError:
                    pass

            print("Invalid color. Please try again.")

    def _scrape_courses(self, school: Dict[str, Any], date: datetime.date) -> Set[str]:
        """Scrape course data from the university website."""
        login_url = school["LoginURL"]
        target_url = f"{school['ScheduleURL']}?start_date_in={date.strftime('%m/%d/%Y')}"

        print(f"Scraping: {target_url}")

        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                # Get credentials
                net_id = input("Enter Net ID: ").strip()
                password = getpass.getpass("Enter Password: ")

                confirm = input("Are you sure your credentials are correct? (y/N): ").strip().lower()
                if confirm != 'y':
                    continue

                # Configure Firefox for headless operation
                options = Options()
                options.add_argument("--headless")

                # Ensures geckodriver is installed
                # Check if the current version of geckodriver exists
                # and if it doesn't exist, download it automatically,
                # then add geckodriver to path
                geckodriver_autoinstaller.install()

                with webdriver.Firefox(options=options) as driver:
                    # Login
                    driver.get(login_url)
                    driver.find_element(By.ID, "UserID").send_keys(net_id)
                    driver.find_element(By.ID, "PIN").send_keys(password)
                    driver.find_element(By.XPATH, "//form[@name='loginform']/p/input").click()

                    # Navigate to the schedule page
                    driver.get(target_url)

                    # Verify login success and scrape courses
                    schedule_table = driver.find_element(By.CLASS_NAME, "datadisplaytable")
                    course_links = schedule_table.find_elements(By.TAG_NAME, "a")

                    course_urls = {link.get_attribute("href") for link in course_links}
                    courses = set()

                    for url in course_urls:
                        driver.get(url)
                        courses.add(driver.page_source)

                    print("Scrape successful!")
                    return courses

            except NoSuchElementException:
                print("Error: Invalid credentials or page structure changed. Please try again.")
                if attempt == max_attempts - 1:
                    raise
            except WebDriverException as e:
                print(f"WebDriver error: {e}")
                if attempt == max_attempts - 1:
                    raise

        return set()

    def _parse_course_data(self, course_html: str, uid: int) -> Optional[Dict[str, Any]]:
        """Parse individual course data from HTML."""
        try:
            parser = BeautifulSoup(course_html, 'html.parser')
            body = parser.find("div", {"class": "pagebodydiv"})
            tables = body.find_all("table", {"class": "datadisplaytable"})

            if len(tables) < 2:
                return None

            course_title = tables[0].find("caption", {"class": "captiontext"}).get_text(strip=True)
            data_table = tables[1].find("tbody")

            if not data_table:
                return None

            rows = data_table.find_all("tr")
            if len(rows) < 2:
                return None

            cells = rows[1].find_all("td")
            if len(cells) < 7:
                return None

            print(f"Parsing: {course_title}")

            # Extract course information
            time_str = cells[1].get_text(strip=True)
            days_str = cells[2].get_text(strip=True)
            location = cells[3].get_text(strip=True)
            course_type_str = cells[5].get_text(strip=True)
            instructor = cells[6].get_text(strip=True)

            course_type = "Lecture" if "Lecture" in course_type_str else "Lab"
            start_hour, start_minute, end_hour, end_minute = self._parse_time(time_str)
            days = self._parse_days(days_str)

            return {
                "uid": uid,
                "type": "Course",
                "title": course_title,
                "backgroundColor": self._get_course_color(course_title),
                "meetingTimes": [{
                    "uid": uid + 1,
                    "courseType": course_type,
                    "instructor": instructor,
                    "location": location,
                    "startHour": start_hour,
                    "startMinute": start_minute,
                    "endHour": end_hour,
                    "endMinute": end_minute,
                    "days": days
                }]
            }

        except Exception as e:
            logger.error(f"Error parsing course data: {e}")
            return None

    def parse(self, school: Dict[str, Any], date: datetime.date) -> None:
        """Main parsing function."""
        output_file = Path("Schedule.csmo")

        try:
            # Scrape course data
            courses = self._scrape_courses(school, date)

            if not courses:
                print("No courses found or scraping failed.")
                return

            # Generate schedule data
            title = self._get_title(school, date)

            # Start building the .csmo file
            schedule_data = {
                "dataCheck": "69761aa6-de4c-4013-b455-eb2a91fb2b76",
                "saveVersion": 4,
                "schedules": [{
                    "title": title,
                    "items": []
                }],
                "currentSchedule": 0
            }

            # Process each course
            uid = 0
            for course_html in courses:
                course_data = self._parse_course_data(course_html, uid)
                if course_data:
                    schedule_data["schedules"][0]["items"].append(course_data)
                    uid += 2

            # Write to a file
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(schedule_data, f, indent=2)

            print(
                f"Schedule complete! Import {output_file} at 'https://gizmoa.com/college-schedule-maker/' to view your schedule.")

        except Exception as e:
            logger.error(f"Error during parsing: {e}")
            print(f"An error occurred: {e}")