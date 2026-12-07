import os.path
from objects import Course, Task, Courselist
from datetime import date, datetime


# the SaveData file holds data in the following form.
# Code/ Name/ name, description, start_time, end_time, do_by + name, description, start_time, end_time, do_by&
# Code/ Name/ name, description, start_time, end_time, do_by + name, description, start_time, end_time, do_by

class SaveFile:
    # used to construct the class so load and save are accessible.
    def __init__(self):
        # create a file to hold information about the cources and 
        self.path= os.path.dirname(__file__)
        self.file = self.path + 'Scheduler/SaveFolder/SaveData.txt'

    # used to save the data about Courses and their tasks every time one of them is updated.
    # takes a list of course as input nad returns null.
    def save(self, course_list: Courselist): # we may need an object that holds multiple courses
        # opens the save_file in order to write data into it.
        with open(self.file, 'w') as save_file:
            # Start at the first course without modifying the original list
            course = course_list.head
            # full loop for writeing the information for each course and its tasks into the file.
            while course != None:
                # writes the code and name of the current course
                save_file.write(f"{course.code}/ {course.name}/ ")
                task = course.head
                # writes the information about the tasks into the file
                while task != None:
                    save_file.write(f"{task.name}, {task.desc}, "f"{task.start_time}, {task.end_time}, {task.do_by}")
                    # Write a separator if another task follows
                    if task.next != None:
                        save_file.write("+ ")
                    # Move to the next task
                    task = task.next
                # Write a separator if another course follows
                if course.next != None:
                    save_file.write("&\n")

                # Move to the next course
                course = course.next
        return
                
                

    # used to load Courses and their corisponding tasks when the program starts.
    # has no input and returns a list of courses with their tasks.
    def load(self):
        # Create an empty course list
        course_list = Courselist()

        if not os.path.exists(self.file):
            return course_list

        # Open the save file for reading
        with open(self.file, 'r') as save_file:
            # Read the entire file
            file_content = save_file.read()

        # Return an empty list if the file contains nothing
        if not file_content.strip():
            return course_list

        # Separate the individual courses
        course_temp_list = file_content.split('&\n')

        # Loop through every saved course
        for course_data in course_temp_list:

            # Separate the course code, name, and tasks
            course_parts = course_data.split('/ ', 2)

            # Skip invalid or incomplete course entries
            if len(course_parts) < 2:
                continue

            # Extract course information
            code = course_parts[0]
            name = course_parts[1]

            # Create a new Course object
            temp = Course(code, name)

            # Retrieve the saved task information
            if len(course_parts) > 2 and course_parts[2].strip():

                # Separate individual tasks
                task_temp_list = course_parts[2].split('+ ')

                # Loop through every task
                for task_data in task_temp_list:

                    # Separate the task's individual fields
                    task_parts = task_data.split(', ')

                    # Check that all task fields exist
                    if len(task_parts) != 5:
                        raise ValueError(
                            f"Invalid task data: {task_data}"
                        )

                    # Extract task information
                    task_name = task_parts[0]
                    desc = task_parts[1]
                    start_time = date.fromisoformat(task_parts[2])
                    end_time = date.fromisoformat(task_parts[3])
                    do_by = date.fromisoformat(task_parts[4])

                    # Create a Task object and add it to the Course
                    temp.add_task(
                        Task(task_name, desc, start_time, end_time, do_by)
                    )

            # Add the completed Course to the Courselist
            course_list.add_course(temp)

        return course_list