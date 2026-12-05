from enum import Enum

# class used to show what part of the task a payload object represents.
class TaskType(Enum):
    START = 0
    END = 1
    DO_BY = 2

# class to hold data about the tasks to be put into day objects
# so day objects do not need to hold full task objects.
class taskPayload:
    def __init__(self, name: String, time : int, task_type: TaskType):
        self.name = name
        self.time = time
        self.task_type = task_type

    def get_name(self):
        return self.name

    def get_time(self):
        return self.time

    def get_task_type(self):
        return self.task_type

# class representing a day.
# holds information about what tasks start and end on the specified day.
# also holds information about when the user wants to get the work done.
class Day:
    def __init__(self):
        self.start_tasks = []
        self.end_tasks = []
        self.do_by_tasks = []

    # adds a task payload to the list with its start time.
    def add_start(self, start_task):
        self.start_tasks.append(start_task)

    # adds a task payload to the list with its end time.
    def add_end(self, end_task):
            self.end_tasks.append(end_task)

    # adds a task payload to the list with its do by time.
    def add_do_by(self, do_by_task):
            self.do_by_tasks.append(do_by_task)

    # deletes task payload in start end and do_by givin the tasks name.
    def delete_start(self, task_name):
        for i in len(self.start_tasks):
            if self.start_tasks[i].name == task_name:
                self.start_tasks.remove(i)
                return
        return

    def delete_end(self, task_name):
        for i in len(self.end_tasks):
            if self.end_tasks[i].name == task_name:
                self.end_tasks.remove(i)
                return
        return

    def delete_do_by(self, task_name):
        for i in len(self.do_by_tasks):
            if self.do_by_tasks[i].name == task_name:
                self.do_by_tasks.remove(i)
                return
        return

    def get_start(self):
        return self.start_tasks

    def get_end(self): 
        return self.end_tasks

    def get_do_by(self):
        return self.do_by_tasks

# month class used to hold days and the previous and next month
# adding a task using a function in month is not realistic
# because some tasks would stretech over multiple months.
class Month:
    def __init__(self, num_days: int):
        # loop for going through and creating days for each day in the month
        for i in num_days:
            self.day[i] = Day()
        self.next = None
        self.prev = None
              
    def set_next(self, next_month):
        # sets the next value to the next month
        self.next = next_month
        # then set that month's prev value to this month
        self.next.prev = self

    # these are rapper functions that call the day functions
    # for the givin day in month
    def add_day_start(self, day_num , start_task):
        self.day[day_num].add_start(start_task)
        return

    def add_day_end(self, day_num , end_task):
        self.day[day_num].add_end(end_task)
        return

    def add_day_do_by(self, day_num , do_by_task):
        self.day[day_num].add_do_by(do_by_task)
        return

    def delete_start (self, day_num: int, task_name):
        self.day[day_num].delete_start(task_name)
        return
    
    def delete_end (self, day_num: int, task_name):
        self.day[day_num].delete_end(task_name)
        return

    def delete_do_by (self, day_num: int, task_name):
        self.day[day_num].delete_do_by(task_name)
        return

    def get_day_start(self, day_num: int):
        return self.day[day_num].get_start()

    def get_day_end(self, day_num: int):
        return self.day[day_num].get_end()

    def get_day_do_by(self, day_num: int):
        return self.day[day_num].get_do_by()

    # these two are used for returning the next and prev month
    def get_next_month(self):
        return self.next

    def get_prev_month(self):
        return self.prev      