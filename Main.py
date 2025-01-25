import datetime
import Parse
import json

schoolsFile = open("Schools.json")
schools = json.load(schoolsFile)

print("Welcome to my university to .csmo schedule parser! Type 'help' to see all commands.")
command = input("Enter a command: ")

while True:
    command = command.split()
    match command[0].lower():
        case "help":
            print("Commands: (caps denote arguments)")
            print("'schools': Prints the available school schedules to parse.")
            print("'parse SCHOOL DATE': Begin parsing the given SCHOOL schedule using data at the DATE (YYYY-MM-DD) "
                  "given.")
            print("'about': Prints information about the program.")
            print("'exit': Exits the program.")

        case "schools":
            print("Available schools:")
            for school in schools:
                for schoolData in schools[school]:
                    print(schoolData["Name"])

        case "parse":
            if len(command) < 2:
                while True:
                    name = input("Enter the school name you would like to parse: ")
                    if name in schools:
                        break
                    else :
                        print("Invalid School Name. Please try again.")
            else :
                name = command[1]
            if len(command) < 3:
                date = input("Enter the date of the schedule you would like to parse, or leave blank for today: ")
                if date == "":
                    date = datetime.date.today()
            else :
                date = command[2]
            for school in schools:
                for schoolData in schools[school]:
                    if name in schoolData["Name"]:
                        Parse.parse(name, date)

        case "about":
            print("About the program:")
            print("This parser was created as a fun side project to: \n"
                  "a) learn python, and \n"
                  "b) automate the creation of a much nicer schedule than one provided by my university.")
            print("Essentially, it parses the HTML of your given college schedule and converts it into a format that "
                  "is readable by an online college"
                  "course scheduler.")
            print("Once the process is complete, head to 'https://gizmoa.com/college-schedule-maker/', import the "
                  "file this program created, and bam!"
                  "Your schedule has been created =)")
            print("I hope it is useful for whomever may happen across this!")
            print("\t- Braden Tucker, the author of this program.")

        case "exit":
            print("Thank you for using my university to .csmo schedule parser!")
            break

        case _:
            print("Invalid command. Type 'help' to see all commands.\n")

    command = input("Enter a command: ").lower()