# for getting the local time
# needed for the calendar display
# WARNING: This module considers Monday to be the first day of the week
import time
from datetime import date, timedelta

# Import the save system and object classes
from FileSave import SaveFile
from objects import Course, Task, Courselist

# path used to get the filepath to where this script is stored
from os import path

# Qt holds Qt namespace constants
# constants so far used for color and box layout alignment
# QSize class holds width & height ints
# QDate holds a date, so far used to initialize a QDateTimeEdit
# pyqtSignal is used for creating custom messages (event-responses)
from PyQt5.QtCore import Qt, QSize, QDate, pyqtSignal

# QBrush used to color in selected regions
# QPen used for drawing lines and outlines
# QColor can be used for customizing QGraphics item colors
# QFont used for customizing fonts, including QGraphicsScene text fonts
# QIcon is how Qt makes use of images (bmp, jpg, ...)
from PyQt5.QtGui import QBrush, QPen, QColor, QFont, QIcon

# QApplication is application object, holds event loop
# QWidget is the basic control class
# QMessageBox is for simple dialogs
# QVBoxLayout used for setting window vertical layout
# QHBoxLayout used for setting window horizontal layout
# QGraphicsScene is a region where graphics are rendered
# QGraphicsView is the QGraphicsScene renderer
# QGraphicsRectItem used for drawing rects in a QGraphicsScene
# QPushButton is a simple button class
# QLabel used for displaying static text
# QLineEdit is a text field
# QDateTimeEdit is a LineEdit specifically for getting date and time
# QListWidget is a control that displays a list of values (strings, ints, etc.)
from PyQt5.QtWidgets import (
    QApplication, 
    QWidget, QMessageBox,
    QVBoxLayout, QHBoxLayout,
    QGraphicsScene, QGraphicsView, QGraphicsLineItem, QGraphicsRectItem,
    QPushButton, QLabel, QLineEdit, QTextEdit, QDateTimeEdit, QListWidget
)

import calendar_bars
import objects

# custom main window class used to host a QGraphicsScene, can host other controls
class MainWindow(QWidget):
    def __init__(self):
        # inherit base class members
        super().__init__()

        # =========================================
        # declare MainWindow member constants
        # =========================================

        # path to directory holding this script
        self.PROGRAM_DIR = path.dirname(__file__)

        self.CALENDAR_WIDTH = 909
        self.CALENDAR_HEIGHT = 688

        # each day gets a label (ex. Sunday for the first column)
        self.DAY_LABEL_HEIGHT = 20

        # divided by 7 for the 7 days of the week
        self.DAY_WIDTH = self.CALENDAR_WIDTH / 7

        self.GRID_HEIGHT = self.CALENDAR_HEIGHT - self.DAY_LABEL_HEIGHT

        self.MONTH_NAME_MAP = ( "January", "February", "March", "April", "May", "June",
                        "July", "August", "September", "October", "November", "December")
        self.MONTH_NUM_DAYS_MAP = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

        # label font
        # not literally a constant but it should be treated as one
        self.FONT = QFont()
        self.FONT.setBold(True)
        self.FONT.setPointSizeF(9)

        # =========================================
        # declare MainWindow member variables
        # =========================================

        # localtime() returns a struct_time object
        # if input is none, returns the exact local time
        # the important struct_time members are tm_year, tm_mon, tm_mday, tm_wday (Monday is 0)
        self.currentDate = time.localtime()

        # displayed year
        self.year = self.currentDate.tm_year

        # displayed month
        self.month = self.currentDate.tm_mon

        # these members hold the value of the earliest month that can be displayed
        self.monthLimit = self.month - 4
        self.yearLimit = self.year
        if (self.monthLimit <= 0):
            self.yearLimit -= 1
            self.monthLimit = 12 + self.monthLimit

        # Create the save system
        self.save_file = SaveFile()

        # Load all saved courses and their tasks
        self.course_list = self.save_file.load()

        # main layout box
        self.vbox = QVBoxLayout(self)

        # list of QGraphicTextItems representing the day numbers in this window's QGraphicsScene
        self.dayNumTextItems = []

        # list of horizontal lines in the calendar
        # the visible number and position of them varies from month to month
        self.hLines = []

        # =========================================
        # rest of MainWindow initialization
        # =========================================

        # set main window caption
        self.setWindowTitle("Key Item Schedule")

        # set window dims and disable resizing
        self.setFixedSize(QSize(1080, 800))

        # create top row control layout box
        topRowBox = QHBoxLayout()

        # create add item/date button and add it to horizontal layout box
        itemListButton = QPushButton("Course List")
        itemListButton.setFixedSize(QSize(120, 26))
        itemListButton.clicked.connect(self.courses)
        topRowBox.addWidget(itemListButton, 20)
        topRowBox.addStretch(33)

        # create month label and add it to horizontal layout
        self.monthLabel = QLabel(self.MONTH_NAME_MAP[self.month - 1])
        self.monthLabel.setFont(self.FONT)
        topRowBox.addWidget(self.monthLabel, 43)
        self.monthLabelPos = topRowBox.count() - 1

        # create month changer buttons
        arrowLocation = self.PROGRAM_DIR + "\\resources\\leftArrow.jpg"
        self.monthBackButton = QPushButton(QIcon(arrowLocation), "")
        self.monthBackButton.setFixedSize(QSize(25, 24))
        self.monthBackButton.clicked.connect(self.prevMonth)
        topRowBox.addWidget(self.monthBackButton, 90)

        arrowLocation = self.PROGRAM_DIR + "\\resources\\rightArrow.jpg"
        monthNextButton = QPushButton(QIcon(arrowLocation), "")
        monthNextButton.setFixedSize(QSize(25, 24))
        monthNextButton.clicked.connect(self.nextMonth)
        topRowBox.addWidget(monthNextButton, 95)

        # add horizontal layout box to vertical layout
        self.vbox.addLayout(topRowBox)

        # configure pen for drawing the day lines
        pen = QPen(Qt.black)
        pen.setWidth(2)

        # create QColor instance
        color = QColor()

        week_count = calendar_bars.month_week_count(self.year, self.month)

        # this is the display height of a calendar day
        dayHeight = self.GRID_HEIGHT / week_count

        # create graphics scene
        scene = QGraphicsScene(0, 0, self.CALENDAR_WIDTH, self.CALENDAR_HEIGHT)
        self.scene = scene
        self.bar_items = []

        # give the day labels a different background color from the rest of the calendar
        dayLabelRect = QGraphicsRectItem(0, 0, self.CALENDAR_WIDTH, self.DAY_LABEL_HEIGHT)
        color.setRgb(0xCC, 0xCC, 0xCC)
        dayLabelRect.setBrush(QBrush(color))
        scene.addItem(dayLabelRect)

        # add day labels
        textItem = scene.addText("Sunday", self.FONT)
        textItem.setPos(30, -6)
        textItem = scene.addText("Monday", self.FONT)
        textItem.setPos(30 + self.DAY_WIDTH, -6)
        textItem = scene.addText("Tuesday", self.FONT)
        textItem.setPos(29 + self.DAY_WIDTH * 2, -6)
        textItem = scene.addText("Wednesday", self.FONT)
        textItem.setPos(13 + self.DAY_WIDTH * 3, -6)
        textItem = scene.addText("Thursday", self.FONT)
        textItem.setPos(24 + self.DAY_WIDTH * 4, -6)
        textItem = scene.addText("Friday", self.FONT)
        textItem.setPos(35 + self.DAY_WIDTH * 5, -6)
        textItem = scene.addText("Saturday", self.FONT)
        textItem.setPos(27 + self.DAY_WIDTH * 6, -6)

        # add line that divides the day labels from their respective columns
        dividerLine = QGraphicsLineItem(0, self.DAY_LABEL_HEIGHT, self.CALENDAR_WIDTH, self.DAY_LABEL_HEIGHT)
        dividerLine.setPen(pen)
        scene.addItem(dividerLine)

        # add vertical lines
        for i in range(8):
            if (i != 7):
                line = QGraphicsLineItem(i * self.DAY_WIDTH, 0, i * self.DAY_WIDTH, self.CALENDAR_HEIGHT)
            else: # needs a correction of 1 here due to floating point math issue
                line = QGraphicsLineItem(i * self.DAY_WIDTH + 1, 0, i * self.DAY_WIDTH + 1, self.CALENDAR_HEIGHT)
            line.setPen(pen)
            scene.addItem(line)

        # add horizontal lines
        vStart = self.DAY_LABEL_HEIGHT + dayHeight
        for i in range(week_count):
            line = QGraphicsLineItem(0, vStart + i * dayHeight, self.CALENDAR_WIDTH, vStart + i * dayHeight)
            line.setPen(pen)
            scene.addItem(line)
            self.hLines.append(line)
        if (week_count != 6):
            line = QGraphicsLineItem(0, 0, 0, 0)
            scene.addItem(line)
            self.hLines.append(line)

        # set weekday to follow anglosphere ordering
        weekday = self.currentDate.tm_wday
        if (weekday == 6): 
            weekday = 0
        else:
            weekday += 1

        # find weekday of first day of month
        dayColumn = self.currentDate.tm_mday % 7
        if (dayColumn != 1):
            if (dayColumn == 0):
                dayColumn = 6
            else:
                dayColumn -= 1
            if (weekday - dayColumn < 0):
                weekday += 7 - dayColumn
            else:
                weekday -= dayColumn     

        # track this for the the monthBack button
        self.lastDayOfPrevMonth = weekday - 1
        if (self.lastDayOfPrevMonth < 0):
            self.lastDayOfPrevMonth = 6

        # add day numbers
        dayNumX = self.DAY_WIDTH * 0.88 # span 88 % of a day's width
        dayNumY = self.DAY_LABEL_HEIGHT
        numDays = self.MONTH_NUM_DAYS_MAP[self.currentDate.tm_mon - 1]
        if (self.month == 2 and self.year % 4 == 0):
            numDays += 1
        for day in range(1, numDays + 1):
            if (day == 10):
                dayNumX = self.DAY_WIDTH * 0.80 # span 80% for double-digit day numbers
            
            textItem = scene.addText(str(day), self.FONT)
            textItem.setPos(dayNumX + weekday * self.DAY_WIDTH, dayNumY)
            self.dayNumTextItems.append(textItem)
            if (weekday == 6):
                weekday = 0
                dayNumY += dayHeight
            else:
                weekday += 1
        # if current month has less than 31 days, add blank text items to scene
        # this way they will be ready in case the user changes the displayed month
        while (day < 31):
            day += 1
            self.dayNumTextItems.append(scene.addText("", self.FONT))

        # track this for the monthNext button
        self.firstDayOfNextMonth = weekday
        if (self.firstDayOfNextMonth > 6):
            self.firstDayOfNextMonth = 0

        self.render_assignment_bars(week_count, dayHeight)

        # create view for the scene and add it to horizontal layout
        view = QGraphicsView(scene)
        self.vbox.addWidget(view)

        # initialize window layout
        self.setLayout(self.vbox)

    def render_assignment_bars(self, week_count, day_height):
        for item in self.bar_items:
            self.scene.removeItem(item)
        self.bar_items.clear()

        grid_start = calendar_bars.first_visible_sunday(self.year, self.month)
        lanes_by_row = {}
        hidden_by_row = {}
        tasks = self.get_all_tasks()

        for task in tasks:
            start_date = self.convert_date(task.start_time)
            do_by_date = self.convert_date(task.do_by)
            due_date = self.convert_date(task.end_time)

            segments = calendar_bars.split_date_range(start_date, due_date, grid_start, week_count)

            items = calendar_bars.draw_assignment_bars(
                self.scene,
                segments,
                self.DAY_WIDTH,
                day_height,
                self.DAY_LABEL_HEIGHT,
                task.name,
                grid_start=grid_start,
                do_by_date=do_by_date,
                lanes_by_row=lanes_by_row,
                hidden_by_row=hidden_by_row
            )
            self.bar_items.extend(items)
        indicators = calendar_bars.draw_overflow_indicators(self.scene, hidden_by_row, day_height,
                                                            self.DAY_LABEL_HEIGHT)
        self.bar_items.extend(indicators)
    # change the displayed month
    # meant to be called by prevMonth() and nextMonth() only
    #
    # weekday param - if prevMonth() called this then it starts as last day of week of month to display,
    #   otherwise it represents first day of week of month
    # isPrev param - flag indicating if prevMonth() called this function
    def monthChange(self, weekday, isPrev):
        # remove top row layout box from scene
        topRowBox = self.vbox.takeAt(0).layout()

        # delete month label
        oldMonthLabel = topRowBox.takeAt(self.monthLabelPos).widget()
        oldMonthLabel.setParent(None)

        # create new month label and insert into top row layout box
        newMonthLabel = QLabel(self.MONTH_NAME_MAP[self.month - 1])
        newMonthLabel.setFont(self.FONT)
        topRowBox.insertWidget(self.monthLabelPos, newMonthLabel, 43)

        # place top row layout box back into the scene
        self.vbox.insertLayout(0, topRowBox)

        # figure out how many horizontal lines to show and the spacings between them
        week_count = calendar_bars.month_week_count(self.year, self.month)
        dayHeight = self.GRID_HEIGHT / week_count

        # reposition horizontal lines
        vStart = self.DAY_LABEL_HEIGHT + dayHeight
        for i in range(week_count):
            self.hLines[i].setLine(0, vStart + i * dayHeight, self.CALENDAR_WIDTH, vStart + i * dayHeight)
        if (week_count != 6):
            self.hLines[i].setLine(0, 0, 0, 0)

        # prep for day number text item positions
        dayNumX = self.DAY_WIDTH * 0.88
        dayNumY = self.DAY_LABEL_HEIGHT

        # determine number of days in current month
        numDays = self.MONTH_NUM_DAYS_MAP[self.month - 1]
        if (self.month == 2 and self.year % 4 == 0):
            numDays += 1

        # find first day of previous month if necessary
        if (isPrev == True):
            # find weekday of first day of month
            dayColumn = numDays % 7
            if (dayColumn != 1):
                if (dayColumn == 0):
                    dayColumn = 6
                else:
                    dayColumn -= 1
                if (weekday - dayColumn < 0):
                    weekday += 7 - dayColumn
                else:
                    weekday -= dayColumn

        self.lastDayOfPrevMonth = weekday - 1
        if (self.lastDayOfPrevMonth < 0):
            self.lastDayOfPrevMonth = 6

        # reposition day numbers
        for day in range(1, numDays + 1):
            self.dayNumTextItems[day - 1].setPlainText(str(day))
            if (day == 10):
                dayNumX = self.DAY_WIDTH * 0.80
            
            self.dayNumTextItems[day - 1].setPos(dayNumX + weekday * self.DAY_WIDTH, dayNumY)

            if (weekday == 6):
                weekday = 0
                dayNumY += dayHeight
            else:
                weekday += 1
        # blank any day numbers the month shouldn't display
        while (day < 31):
            day += 1
            self.dayNumTextItems[day - 1].setPlainText("")

        self.firstDayOfNextMonth = weekday
        self.render_assignment_bars(week_count, dayHeight)

    # display previous month
    def prevMonth(self):
        # update display month and display year
        self.month -= 1
        if (self.month < 1):
            self.month = 12
            self.year -= 1

        # disable monthBack button if 4-month back limit has been reached
        if (self.year == self.yearLimit and self.month == self.monthLimit):
            self.monthBackButton.setEnabled(False)

        self.monthChange(self.lastDayOfPrevMonth, True)    

    # display next month
    def nextMonth(self):
        # update display month and display year
        self.month += 1
        if (self.month > 12):
            self.month = 1
            self.year += 1

        # ensure monthBack button is enabled
        if (not self.monthBackButton.isEnabled()):
            self.monthBackButton.setEnabled(True)

        self.monthChange(self.firstDayOfNextMonth, False)

    # opens Courses dialog
    def courses(self):
        self.dlg = CoursesDlg(self.save_file, self.course_list)
        self.dlg.setWindowModality(Qt.ApplicationModal)
        self.dlg.tasksChanged.connect(self.refresh_assignment_bars)
        self.dlg.show()

    def refresh_assignment_bars(self):
        week_count = calendar_bars.month_week_count(self.year, self.month)
        day_height = self.GRID_HEIGHT / week_count
        self.render_assignment_bars(week_count, day_height)
    
    # event handler for the main window
    # since it is called so frequently, it is used to track the current date
    def event(self, e):
        
        # update current date and month limit if necessary
        if (self.currentDate.tm_mday != time.localtime().tm_mday): 
            self.currentDate.tm_mday = time.localtime()

            self.monthLimit = self.currrentDate.tm_mon
            self.yearLimit = self.currentDate.tm_year
            if (self.monthLimit <= 0):
                self.yearLimit -= 1
                self.monthLimit = 12 + self.monthLimit

        # handle events
        return super().event(e)

    def get_all_tasks(self):

        # Create a list to temporarily hold all tasks
        tasks = []

        # Start at the first course
        course = self.course_list.head

        # Loop through every course
        while course != None:

            # Start at the first task in this course
            task = course.head

            # Loop through every task in this course
            while task != None:

                # Add the task object to our temporary list
                tasks.append(task)

                # Move to the next task
                task = task.next

            # Move to the next course
            course = course.next

        # Return all collected task objects
        return tasks

    def convert_date(self, value):

        # If the value is already a date, return it
        if isinstance(value, date):
            return value

        # Otherwise convert the string into a date
        return date.fromisoformat(value)

class CoursesDlg(QWidget):
    tasksChanged = pyqtSignal()

    def __init__(self, save_file: SaveFile, course_list: Courselist):
        super().__init__() # import base class members

        # create pointers to MainWindow's save_file and course_list vars
        self.save_file = save_file
        self.course_list = course_list
        self.calendar_refresh_pending = False

        # set dialog caption and dims
        self.setWindowTitle("Courses")
        self.setFixedSize(600, 480)

        # create main layout box
        coursesHBox = QHBoxLayout(self)

        # create course list layout box
        coursesVBox = QVBoxLayout()

        # init label font
        font = QFont()
        font.setBold(True)
        font.setPointSizeF(9)

        # draw "Courses" above the course list
        coursesLabel = QLabel("Courses")
        coursesLabel.setFont(font)
        coursesVBox.addWidget(coursesLabel)

        # init course list
        self.courseListView = QListWidget()
        self.courseListView.itemSelectionChanged.connect(self.enableButtons)

        # get head
        course = self.course_list.head

        # add course names to listView
        while (type(course) != type(None)):
            temp = course.name + " - " + course.code
            self.courseListView.addItem(temp)
            course = course.next

        # display course list
        coursesVBox.addWidget(self.courseListView)

        coursesHBox.addLayout(coursesVBox)

        # create layout box for the add, edit, delete and save buttons
        courseControlVBox = QVBoxLayout()

        # create Add Course button
        addCourseButton = QPushButton("Add")
        addCourseButton.setFixedSize(QSize(75, 24))
        addCourseButton.clicked.connect(self.addCourse)
        courseControlVBox.addWidget(addCourseButton)

        # create Edit Course button
        self.editCourseButton = QPushButton("Edit")
        self.editCourseButton.setFixedSize(QSize(75, 24))
        self.editCourseButton.clicked.connect(self.editCourse)
        courseControlVBox.addWidget(self.editCourseButton)

        # create Delete Course button
        self.deleteCourseButton = QPushButton("Delete")
        self.deleteCourseButton.setFixedSize(QSize(75, 24))
        self.deleteCourseButton.clicked.connect(self.deleteCourse)
        courseControlVBox.addWidget(self.deleteCourseButton)

        # create save button
        saveButton = QPushButton("Save")
        saveButton.setFixedSize(QSize(75, 24))
        saveButton.clicked.connect(self.saveCourses)
        courseControlVBox.addWidget(saveButton)

        coursesHBox.addLayout(courseControlVBox)

        self.setLayout(coursesHBox)

        self.disableButtons()

    # open addCourse dialog
    def addCourse(self):
        self.addCourseDlg = AddCourseDlg()
        self.addCourseDlg.setWindowModality(Qt.ApplicationModal)
        self.addCourseDlg.sendCourse.connect(self.receiveCourse)
        self.addCourseDlg.show()

    # get course name and code from addCourse dialog and add to course list
    def receiveCourse(self, courseName, courseCode):
        tempCourse = objects.Course(courseCode, courseName)
        self.course_list.add_course(tempCourse)
        self.courseListView.addItem(courseName) # display course name in list view

    # open task dialog for the selected course
    def editCourse(self):
        name = self.courseListView.item(self.courseListView.currentRow()).text()
        course = self.course_list.head
        while (name != course.name):
            course = course.next
        
        self.editCourseDlg = TasksDlg(self.save_file, self.course_list, course)
        self.editCourseDlg.setWindowModality(Qt.ApplicationModal)
        self.editCourseDlg.tasksChanged.connect(self.mark_calendar_refresh_pending)
        self.editCourseDlg.show()

    # delete the selected course
    def deleteCourse(self):
        selectedRow = self.courseListView.currentRow()

        # remove from ListView and retrieve course name
        name = self.courseListView.takeItem(selectedRow).text()

        # delete course from CourseList
        if self.course_list.remove_course(name):
            self.mark_calendar_refresh_pending()

        # disable edit and delete buttons if all courses removed
        if (self.courseListView.count() == 0):
            self.disableButtons()

    def mark_calendar_refresh_pending(self):
        """
        Purpose: Record that a task change requires a calendar refresh.
        Input: None beyond the Courses dialog instance.
        Output: None. Sets calendar_refresh_pending to True.
        Assumptions: The shared course list has already been updated.
        Author: Kevin Le
        """
        self.calendar_refresh_pending = True

    def closeEvent(self, event):
        """
        Purpose: Request one calendar refresh when the Courses dialog closes
            after changes that affect assignment bars.
        Input: The Qt close event for the Courses dialog.
        Output: None. Clears the pending flag and emits tasksChanged once
            if the close event is accepted and a refresh is pending.
        Assumptions: Qt calls this method when a close is requested.
        Author: Kevin Le
        """
        super().closeEvent(event)

        if event.isAccepted() and self.calendar_refresh_pending:
            self.calendar_refresh_pending = False
            self.tasksChanged.emit()

    # saves course_list
    def saveCourses(self):
        self.save_file.save(self.course_list)
        dlg = QMessageBox(self)
        dlg.setWindowTitle("Done")
        dlg.setText("Courses saved!")
        dlg.exec()

    # enable the edit and delete buttons when a course is selected
    def enableButtons(self):
        if (not self.deleteCourseButton.isEnabled()):
            self.deleteCourseButton.setEnabled(True)
            self.editCourseButton.setEnabled(True)

    # disable the edit and delete buttons when no courses in list
    def disableButtons(self):
        self.deleteCourseButton.setEnabled(False)
        self.editCourseButton.setEnabled(False)

class AddCourseDlg(QWidget):
    sendCourse = pyqtSignal(str, str) # signal used to send course info to parent window
    def __init__(self):
        super().__init__() #inherit base class members

        # set dialog caption and set dims
        self.setWindowTitle("Add Course")
        self.setFixedSize(QSize(400, 280))

        # create layout box for this dialog
        mainVBox = QVBoxLayout(self)

        # create column VBoxes
        rowTop = QHBoxLayout()
        rowMid = QHBoxLayout()
        rowBottom = QHBoxLayout()

        # init label font
        font = QFont()
        font.setPointSizeF(9)

        # prompt user to enter course name
        namePrompt = QLabel("Enter Course Name:")
        namePrompt.setFont(font)
        rowTop.addWidget(namePrompt)

        # create line edit for receiving a course name
        self.nameField = QLineEdit()
        self.nameField.setFixedSize(QSize(130, 20))
        rowTop.addWidget(self.nameField)

        # prompt user to enter course number (ex. 2633)
        codePrompt = QLabel("Enter Course Number:")
        codePrompt.setFont(font)
        rowMid.addWidget(codePrompt)

        # create line edit for receiving a course number
        self.codeField = QLineEdit()
        self.codeField.setFixedSize(QSize(130, 20))
        rowMid.addWidget(self.codeField)

        # add cancel button
        cancelButton = QPushButton("Cancel")
        cancelButton.setFixedSize(QSize(80, 28))
        cancelButton.clicked.connect(self.close) # close dialog when clicked
        rowBottom.addWidget(cancelButton)

        # add addCourse button
        addCourseButton = QPushButton("Add Course")
        addCourseButton.setFixedSize(QSize(120, 28))
        addCourseButton.clicked.connect(self.addCourse)
        rowBottom.addWidget(addCourseButton)

        # set dialog layout
        mainVBox.addLayout(rowTop)
        mainVBox.addLayout(rowMid)
        mainVBox.addLayout(rowBottom)
        self.setLayout(mainVBox)

    # add course to course list and close dialog
    def addCourse(self):
        self.sendCourse.emit(self.nameField.text(), self.codeField.text())
        self.close()

class TasksDlg(QWidget):
  
    # Task handlers emit this after updating the shared course list successfully.
    tasksChanged = pyqtSignal()
    def __init__(self, save_file: SaveFile, course_list: Courselist, course: Course):
        super().__init__() # inherit base class members

        # create local pointers to MainWindow's save_file and course_list vars
        self.save_file = save_file
        self.course_list = course_list
        self.course = course

        # set dialog caption and dims
        self.setWindowTitle("Course Tasks")
        self.setFixedSize(481, 356)

        # create main layout box
        tasksHBox = QHBoxLayout(self)

        # create task list layout box
        tasksVBox = QVBoxLayout()

        # init label font
        font = QFont()
        font.setBold(True)
        font.setPointSizeF(9)

        # draw course name above the tasks list
        courseLabel = QLabel(course.name)
        courseLabel.setFont(font)
        tasksVBox.addWidget(courseLabel)

        # init task list
        self.taskListView = QListWidget()
        self.taskListView.itemSelectionChanged.connect(self.enableDelete)

        # add task names to listView
        task = course.head
        while (type(task) != type(None)):
            self.taskListView.addItem(task.name)
            task = task.next

        # display task list
        tasksVBox.addWidget(self.taskListView)

        tasksHBox.addLayout(tasksVBox)

        # create layout box for the add, delete and save buttons
        taskControlVBox = QVBoxLayout()

        # create Add Task button
        addTaskButton = QPushButton("Add")
        addTaskButton.setFixedSize(QSize(75, 24))
        addTaskButton.clicked.connect(self.addTask)
        taskControlVBox.addWidget(addTaskButton)

        # create Delete Task button
        self.deleteTaskButton = QPushButton("Delete")
        self.deleteTaskButton.setFixedSize(QSize(75, 24))
        self.deleteTaskButton.clicked.connect(self.deleteTask)
        taskControlVBox.addWidget(self.deleteTaskButton)

        # create save button
        saveButton = QPushButton("Save")
        saveButton.setFixedSize(QSize(75, 24))
        saveButton.clicked.connect(self.saveCourses)
        taskControlVBox.addWidget(saveButton)

        tasksHBox.addLayout(taskControlVBox)

        self.setLayout(tasksHBox)

        self.disableDelete()

    # opens an AddTask dialog
    def addTask(self):
        self.addTaskDlg = AddTaskDlg()
        self.addTaskDlg.setWindowModality(Qt.ApplicationModal)
        self.addTaskDlg.sendTask.connect(self.receiveTask)
        self.addTaskDlg.show()

    # adds newly created task to course and the listview
    def receiveTask(self, task: Task):
        self.course.add_task(task)
        self.taskListView.addItem(task.name)

    def deleteTask(self):
        selectedRow = self.taskListView.currentRow()

        # remove from ListView and retrieve task name
        name = self.taskListView.takeItem(selectedRow).text()

        # delete task from course
        self.course.remove_task(name)

        # disable delete button if all courses removed
        if (self.taskListView.count() == 0):
            self.disableDelete()

    # saves course_list
    def saveCourses(self):
        self.save_file.save(self.course_list)
        dlg = QMessageBox(self)
        dlg.setWindowTitle("Done")
        dlg.setText("Courses saved!")
        dlg.exec()

    def enableDelete(self):
        if (not self.deleteTaskButton.isEnabled()):
            self.deleteTaskButton.setEnabled(True)

    def disableDelete(self):
        self.deleteTaskButton.setEnabled(False)

class AddTaskDlg(QWidget):
    sendTask = pyqtSignal(Task) # signal used to send task info to parent window
    def __init__(self):
        super().__init__() # inherit base class members

        # set dialog caption and set dims
        self.setWindowTitle("Add Task")
        self.setFixedSize(QSize(480, 240))

        # get current time
        presentTime = time.localtime()

        # create layout box for this dialog
        mainVBox = QVBoxLayout(self)

        # create column VBoxes
        nameHBox = QHBoxLayout()
        descriptionHBox = QHBoxLayout()
        startTimeHBox = QHBoxLayout()
        endTimeHBox = QHBoxLayout()
        doByHBox = QHBoxLayout()
        okcancelHBox = QHBoxLayout()

        # init label font
        font = QFont()
        font.setPointSizeF(9)

        # prompt user to enter task name
        namePrompt = QLabel("Enter Task (Ex. Term Test 3):")
        namePrompt.setFont(font)
        nameHBox.addWidget(namePrompt)

        # create line edit for receiving a task name
        self.nameField = QLineEdit()
        self.nameField.setFixedSize(QSize(130, 20))
        nameHBox.addWidget(self.nameField)

        # prompt user to enter a description of the task
        descPrompt = QLabel("Task Description (optional):")
        descPrompt.setFont(font)
        descriptionHBox.addWidget(descPrompt)

        # create text field for receiving a description of the task
        self.descField = QTextEdit()
        self.descField.setFixedSize(QSize(130, 40))
        self.descField.setAcceptRichText(False)
        descriptionHBox.addWidget(self.descField)

        # prompt user for task start time
        startField = QLabel("Enter when task starts/occurs:")
        startField.setFont(font)
        startTimeHBox.addWidget(startField)

        # create date time edit for receiving a start time
        self.startTimePicker = QDateTimeEdit(QDate(presentTime.tm_year,
                                                    presentTime.tm_mon,
                                                    presentTime.tm_mday))
        self.startTimePicker.setFixedSize(QSize(130, 20))
        self.startTimePicker.setCalendarPopup(True)
        startTimeHBox.addWidget(self.startTimePicker)

        # prompt user for task end time
        endField = QLabel("Enter when task ends/is due:")
        endField.setFont(font)
        endTimeHBox.addWidget(endField) # Lee endField

        # create date time edit for receiving an end time
        self.endTimePicker = QDateTimeEdit(QDate(presentTime.tm_year,
                                                    presentTime.tm_mon,
                                                    presentTime.tm_mday))
        self.endTimePicker.setFixedSize(QSize(130, 20))
        self.endTimePicker.setCalendarPopup(True)
        endTimeHBox.addWidget(self.endTimePicker)

        # prompt user for do by date
        doByField = QLabel("Enter tasks 'do-by' date (optional):")
        doByField.setFont(font)
        doByHBox.addWidget(doByField)

        # create date time edit for receiving a do by time
        self.doByPicker = QDateTimeEdit(QDate(presentTime.tm_year,
                                                presentTime.tm_mon,
                                                presentTime.tm_mday))
        self.doByPicker.setFixedSize(QSize(130, 20))
        self.doByPicker.setCalendarPopup(True)
        doByHBox.addWidget(self.doByPicker)

        # add cancel button
        cancelButton = QPushButton("Cancel")
        cancelButton.setFixedSize(QSize(75, 24))
        cancelButton.clicked.connect(self.close) # close dialog when clicked
        okcancelHBox.addWidget(cancelButton)

        # add addCourse button
        addTaskButton = QPushButton("Add Task")
        addTaskButton.setFixedSize(QSize(75, 24))
        addTaskButton.clicked.connect(self.addTask)
        okcancelHBox.addWidget(addTaskButton)

        # set dialog layout
        mainVBox.addLayout(nameHBox)
        mainVBox.addLayout(descriptionHBox)
        mainVBox.addLayout(startTimeHBox)
        mainVBox.addLayout(endTimeHBox)
        mainVBox.addLayout(doByHBox)
        mainVBox.addLayout(okcancelHBox)
        self.setLayout(mainVBox)

    def addTask(self):
        year = self.startTimePicker.date().year()
        month = self.startTimePicker.date().month()
        day = self.startTimePicker.date().day()
        start = date(year, month, day)

        year = self.endTimePicker.date().year()
        month = self.endTimePicker.date().month()
        day = self.endTimePicker.date().day()
        end = date(year, month, day)

        year = self.doByPicker.date().year()
        month = self.doByPicker.date().month()
        day = self.doByPicker.date().day()
        doBy = date(year, month, day)

        self.sendTask.emit(Task(self.nameField.text(),
                                self.descField.toPlainText(),
                                start, end, doBy))
        self.close()

# create application instance
application = QApplication([])

# create main window
mainWindow = MainWindow()

# display main window
mainWindow.show()

# run (start?) event loop
application.exec()
