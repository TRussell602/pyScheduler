
# class representing a day.
# holds information about what tasks start and end on the specified day.
# also holds information about when the user wants to get the work done.
class day:
    def __init__(self):
        self.start_tasks = []
        self.end_tasks = []
        self.do_by_tasks = []

    # adds a task to the list with its start time and date.
    def add_start(self, start_task):
        self.start_tasks.append(start_task)

    # adds a task to the list with its end time and date.
    def add_end(self, end_task):
            self.end_tasks.append(end_task)

    # adds a task to the list with its do by time and date.
    def add_do_by(self, do_by_task):
            self.do_by_tasks.append(do_by_task)

# month class used to hold days and the previous and next month
# adding a task using a function in month is not realistic
# because some tasks would stretech over multiple months.
class month:
    def __init__(self, num_days: int, days: day[31]):
        for i in num_days:
            self.day[i] = days[i]
        self.next = None
        self.prev = None
              
    def set_next(self, next_month):
         # sets the next value to the next month
         self.next = next_month
         # then set that month's prev value to this month
         self.next.prev = self
        
        
        
        