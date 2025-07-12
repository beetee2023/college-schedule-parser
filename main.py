#!/usr/bin/env python3
"""
University to .csmo schedule parser
Author: Braden Tucker
"""

import datetime
import json
import sys
from pathlib import Path
from typing import Dict, Any

from parse import ScheduleParser


class ScheduleParserCLI:
    """Command-line interface for the schedule parser."""
    
    def __init__(self, schools_file: str = "Schools.json"):
        self.schools_file = Path(schools_file)
        self.schools = self._load_schools()
        self.parser = ScheduleParser()
        
    def _load_schools(self) -> Dict[str, Any]:
        """Load schools configuration from JSON file."""
        try:
            with open(self.schools_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: {self.schools_file} not found.")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error parsing {self.schools_file}: {e}")
            sys.exit(1)
    
    def _print_help(self) -> None:
        """Print available commands."""
        help_text = """
Commands: (caps denote arguments)
'schools': Prints the available school schedules to parse.
'parse SCHOOL DATE': Begin parsing the given SCHOOL schedule using data at the DATE (YYYY-MM-DD) given.
'about': Prints information about the program.
'exit': Exits the program.
        """.strip()
        print(help_text)
    
    def _print_schools(self) -> None:
        """Print available schools."""
        if not self.schools:
            print("No schools available.")
            return
        
        print("Available schools:")
        for school in self.schools:
            print(f"  - {school}")
    
    def _parse_command(self, command: str) -> None:
        """Handle the parse command."""
        args = command.split()[1:]
        
        if not args:
            print("Error: School name is required for parse command.")
            return
        
        school_name = args[0].capitalize()
        if school_name not in self.schools:
            print(f"Error: School '{school_name}' not found. Use 'schools' to see available options.")
            return
        
        # Use provided date or today's date
        date_str = args[1] if len(args) > 1 else datetime.date.today().isoformat()
        
        try:
            date = datetime.datetime.fromisoformat(date_str).date()
        except ValueError:
            print(f"Error: Invalid date format '{date_str}'. Please use YYYY-MM-DD format.")
            return
        
        school_config = self.schools[school_name]
        self.parser.parse(school_config, date)
    
    def _print_about(self) -> None:
        """Print program information."""
        about_text = """
About the program:
This parser was created as a fun side project to:
a) learn python, and
b) automate the creation of a much nicer schedule than one provided by my university.

Essentially, it parses the HTML of your given college schedule and converts it into a format that
is readable by an online college course scheduler.

Once the process is complete, head to 'https://gizmoa.com/college-schedule-maker/', import the
file this program created, and bam! Your schedule has been created =)

I hope it is useful for whomever may happen across this!
    - Braden Tucker, the author of this program.
        """.strip()
        print(about_text)
    
    def run(self) -> None:
        """Main CLI loop."""
        print("Welcome to my university to .csmo schedule parser! Type 'help' to see all commands.")
        
        while True:
            try:
                command = input("Enter a command: ").strip().lower()
                
                if not command:
                    continue

                if command == 'help':
                    self._print_help()
                elif command == 'schools':
                    self._print_schools()
                elif command.startswith('parse'):
                    self._parse_command(command)
                elif command == 'about':
                    self._print_about()
                elif command == 'exit':
                    print("Thank you for using my university to .csmo schedule parser!")
                    break
                else:
                    print("Invalid command. Type 'help' to see all commands.")
                    
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"An error occurred: {e}")


def main():
    """Entry point for the application."""
    cli = ScheduleParserCLI()
    cli.run()


if __name__ == "__main__":
    main()