# College Schedule Parser

A Python-based command-line tool that automatically converts course schedules into .csmo format to be imported into
[College Schedule Maker](https://gizmoa.com/college-schedule-maker/).

## Features

- Automated schedule extraction from university websites
- Converts schedules to .csmo format
- Command-line interface for easy interaction
- Support for multiple universities
- Configurable school settings via JSON
- Error handling and user-friendly messages

## Requirements

- Python 3.10 or higher
- Internet connection for accessing university portals
- University login credentials

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/beetee2023/CollegeScheduleParser.git
   cd CollegeScheduleParser
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv .venv
   # On Windows
   .venv\Scripts\activate
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the main script:
   ```bash
   python main.py
   ```

2. Available commands:
   - `help`: Display available commands
   - `schools`: List available school schedules to parse
   - `parse SCHOOL [DATE]`: Parse the schedule for the specified school (optionally for a specific date in YYYY-MM-DD format)
   - `about`: Display information about the program
   - `exit`: Exit the program

3. When parsing a schedule:
   - You'll be prompted for your university login credentials
   - You'll be asked to provide a title for the schedule (or use the default)
   - You'll need to select colors for each course (predefined colors are available)

4. After parsing is complete, a `Schedule.csmo` file will be generated
   - Import this file at [College Schedule Maker](https://gizmoa.com/college-schedule-maker/) to view/print your schedule

## Configuration

### Adding a New School

To add support for a new university, edit the `Schools.json` file:

```json
{
  "UniversityName": {
    "Hemisphere": "N",
    "LoginURL": "https://university-login-url.edu/foo",
    "ScheduleURL": "https://university-schedule-url.edu/foo"
  }
}
```

- `Hemisphere`: "N" for Northern Hemisphere, "S" for Southern Hemisphere (affects season determination)
- `LoginURL`: The URL for the university's login page
- `ScheduleURL`: The URL for the university's schedule page

### Customizing Colors

You can add or modify predefined colors in the `colors.json` file:

```json
{
  "color name": "#HEXCODE",
  "another color": "#HEXCODE"
}
```

## Example Output

The parser generates a `Schedule.csmo` file in JSON format that includes:
- Course information (title, type, location)
- Meeting times (days, start/end times)
- Visual customization (background colors)

## Troubleshooting

- **Login Issues**: Ensure your credentials are correct and the university's portal structure hasn't changed
- **Parsing Errors**: Check if the university's schedule page format has been updated
- **WebDriver Errors**: Verify that geckodriver is properly installed and compatible

## License

This project is open source and available under the [Mozilla Public License 2.0](LICENSE).

## Author

Created by Braden Tucker as a side project to learn Python and automate university schedule creation.
