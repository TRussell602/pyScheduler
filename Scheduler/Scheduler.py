# for getting the local time
# needed for the calendar display
# WARNING: This module considers Monday to be the first day of the week
import time
from datetime import date, timedelta

# Import the save system and object classes
from FileSave import SaveFile
from objects import Course, Task, Courselist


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
from PyQt5.QtGui import QBrush, QPen, QColor, QFont

# QApplication is application object, holds event loop
# QWidget is the basic control class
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
    QWidget,
    QVBoxLayout, QHBoxLayout,
    QGraphicsScene, QGraphicsView, QGraphicsLineItem, QGraphicsRectItem,
    QPushButton, QLabel, QLineEdit, QDateTimeEdit, QListWidget
)

import calendar_bars
import objects

# custom main window class used to host a QGraphicsScene, can host other controls
class MainWindow(QWidget):

    # localtime() returns a struct_time object
    # if input is none, returns the exact local time
    # the important struct_time members are tm_year, tm_mon, tm_mday, tm_wday (Monday is 0)
    currentDate = time.localtime()

    def __init__(self):
        # inherit base class members
        super().__init__()

        # Create the save system
        self.save_file = SaveFile()

        # Load all saved courses and their tasks
        self.course_list = self.save_file.load()

        # set main window caption
        self.setWindowTitle("Key Item Schedule")

        # set window dims and disable resizing
        self.setFixedSize(QSize(851, 679))
        
        # create vertical layout box
        vbox = QVBoxLayout(self)

        CALENDAR_WIDTH = 826
        CALENDAR_HEIGHT = 625

        # create top row control layout box
        topRowBox = QHBoxLayout()

        # create add item/date button and add it to horizontal layout box
        itemListButton = QPushButton("Course List")
        itemListButton.setFixedSize(QSize(75, 24))
        itemListButton.clicked.connect(self.courses)
        topRowBox.addWidget(itemListButton, 20)
        topRowBox.addStretch(33)

        self.monthNameMap = ( "January", "February", "March", "April", "May", "June",
                        "July", "August", "September", "October", "November", "December")
        self.monthNumDaysMap = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

        # init label font
        font = QFont()
        font.setBold(True)
        font.setPointSizeF(9)

        #create month label and add it to horizontal layout
        monthLabel = QLabel(self.monthNameMap[self.currentDate.tm_mon - 1])
        monthLabel.setFont(font)
        topRowBox.addWidget(monthLabel, 47)

        # add horizontal layout box to vertical layout
        vbox.addLayout(topRowBox)

        # configure pen for drawing the day lines
        pen = QPen(Qt.black)
        pen.setWidth(2)

        # create QColor instance
        color = QColor()

        # each day gets a label (ex. Sunday for the first column)
        DAY_LABEL_HEIGHT = 20

        # dims for individual day rectangles in the calendar
        year = self.currentDate.tm_year
        month = self.currentDate.tm_mon
        week_count = calendar_bars.month_week_count(year, month)
        
        DAY_WIDTH = CALENDAR_WIDTH / 7
        grid_height = CALENDAR_HEIGHT - DAY_LABEL_HEIGHT
        DAY_HEIGHT = grid_height / week_count

        # create graphics scene
        self.scene = QGraphicsScene(0, 0, CALENDAR_WIDTH, CALENDAR_HEIGHT)

        # give the day labels a different background color from the rest of the calendar
        dayLabelRect = QGraphicsRectItem(0, 0, CALENDAR_WIDTH, DAY_LABEL_HEIGHT)
        color.setRgb(0xCC, 0xCC, 0xCC)
        dayLabelRect.setBrush(QBrush(color))
        self.scene.addItem(dayLabelRect)

        # add day labels
        textItem = self.scene.addText("Sunday", font)
        textItem.setPos(30, 0)
        textItem = self.scene.addText("Monday", font)
        textItem.setPos(30 + DAY_WIDTH, 0)
        textItem = self.scene.addText("Tuesday", font)
        textItem.setPos(29 + DAY_WIDTH * 2, 0)
        textItem = self.scene.addText("Wednesday", font)
        textItem.setPos(19 + DAY_WIDTH * 3, 0)
        textItem = self.scene.addText("Thursday", font)
        textItem.setPos(24 + DAY_WIDTH * 4, 0)
        textItem = self.scene.addText("Friday", font)
        textItem.setPos(35 + DAY_WIDTH * 5, 0)
        textItem = self.scene.addText("Saturday", font)
        textItem.setPos(28 + DAY_WIDTH * 6, 0)

        # add line that divides the day labels from their respective columns
        dividerLine = QGraphicsLineItem(0, DAY_LABEL_HEIGHT, CALENDAR_WIDTH, DAY_LABEL_HEIGHT)
        dividerLine.setPen(pen)
        self.scene.addItem(dividerLine)

        # add vertical lines
        for i in range(8):
            if (i != 7):
                line = QGraphicsLineItem(i * DAY_WIDTH, 0, i * DAY_WIDTH, CALENDAR_HEIGHT)
            else: # needs a correction of 1 here due to floating point math issue
                line = QGraphicsLineItem(i * DAY_WIDTH + 1, 0, i * DAY_WIDTH + 1, CALENDAR_HEIGHT)
            line.setPen(pen)
            self.scene.addItem(line)

        # add horizontal lines
        vStart = DAY_LABEL_HEIGHT + DAY_HEIGHT
        for i in range(week_count):
            line = QGraphicsLineItem(0, vStart + i * DAY_HEIGHT, CALENDAR_WIDTH, vStart + i * DAY_HEIGHT)
            line.setPen(pen)
            self.scene.addItem(line)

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

        # add day numbers
        dayNumX = DAY_WIDTH / 100 * 88
        dayNumY = DAY_LABEL_HEIGHT
        numDays = self.monthNumDaysMap[self.currentDate.tm_mon - 1]
        for day in range(1, numDays + 1):
            if (day == 10):
                dayNumX = DAY_WIDTH / 100 * 80
            
            textItem = self.scene.addText(str(day), font)
            textItem.setPos(dayNumX + weekday * DAY_WIDTH, dayNumY)
            
            if (weekday == 6):
                weekday = 0
                dayNumY += DAY_HEIGHT
            else:
                weekday += 1

        grid_start = calendar_bars.first_visible_sunday(year, month)
        lanes_by_row = {}

        # Retrieve all saved tasks
        tasks = self.get_all_tasks()

        # Loop through every task
        for task in tasks:

            # Convert the task dates into Python date objects
            start_date = self.convert_date(task.start_time)
            do_by_date = self.convert_date(task.do_by)
            due_date = self.convert_date(task.end_time)
            
            # Determine which calendar cells the task occupies
            segments = calendar_bars.split_date_range(
                start_date,
                due_date,
                grid_start,
                week_count
            )

            # Draw the task's calendar bars
            calendar_bars.draw_assignment_bars(
                self.scene,
                segments,
                DAY_WIDTH,
                DAY_HEIGHT,
                DAY_LABEL_HEIGHT,
                task.name,
                grid_start=grid_start,
                start_date=start_date,
                do_by_date=do_by_date,
                due_date=due_date,
                lanes_by_row=lanes_by_row
            )

        
        # create view for the scene and add it to horizontal layout
        view = QGraphicsView(self.scene)
        vbox.addWidget(view)

        # initialize window layout
        self.setLayout(vbox)

    # opens Courses dialog
    def courses(self):
        self.dlg = coursesDlg()
        self.dlg.setWindowModality(Qt.ApplicationModal)
        #self.dlg.closeMsg.connect(self.onItemListClosed) # used for receiving msg from child
        self.dlg.show()

    #def onItemListClosed(self):
        #self.drawCalendar()
    
    # event handler for the main window
    # since it is called so frequently, it is used to track the current date
    def event(self, e):
        
        # update current date if necessary
        if (self.currentDate.tm_mday != time.localtime().tm_mday): 
            self.currentDate.tm_mday = time.localtime()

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

class itemListDlg(QWidget):
#    currently unused
#    closeMsg = pyqtSignal()

    def __init__(self):
        super().__init__() # import base class members

        # set dialog caption and dims
        self.setWindowTitle("Courses")
        self.setFixedSize(481, 356)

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

        # display course list
        self.courseListView = QListWidget()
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
        editCourseButton = QPushButton("Edit")
        editCourseButton.setFixedSize(QSize(75, 24))
        courseControlVBox.addWidget(editCourseButton)

        # create Delete Course button
        deleteCourseButton = QPushButton("Delete")
        deleteCourseButton.setFixedSize(QSize(75, 24))
        courseControlVBox.addWidget(deleteCourseButton)

        # create save button
        saveButton = QPushButton("Save")
        saveButton.setFixedSize(QSize(75, 24))
        courseControlVBox.addWidget(saveButton)

        coursesHBox.addLayout(courseControlVBox)

        self.setLayout(coursesHBox)

    # open addCourse dialog
    def addCourse(self):
        self.dlg = addCourseDlg()
        self.dlg.setWindowModality(Qt.ApplicationModal)
        self.dlg.sendCourse.connect(self.receiveCourse)
        self.dlg.show()

    # get course name and code from addCourse dialog and add to course list
    def receiveCourse(self, courseName, courseCode):
        tempCourse = objects.Course(courseCode, courseName)
        self.courseList.add_task(tempCourse)
        self.courseListView.addItem(courseName) # display course name in list view

class addCourseDlg(QWidget):
    courseName = "" # stores course name
    courseCode = "" # stores course code
    sendCourse = pyqtSignal(str, str) # signal used to send course info to parent window
    def __init__(self):
        super().__init__() #inherit base class members

        # set dialog caption and set dims
        self.setWindowTitle("Add Course")
        self.setFixedSize(QSize(280, 150))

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
        nameField = QLineEdit()
        nameField.setFixedSize(QSize(130, 20))
        nameField.textEdited.connect(self.updateName)
        rowTop.addWidget(nameField)

        # prompt user to enter course number (ex. 2633)
        codePrompt = QLabel("Enter Course Number:")
        codePrompt.setFont(font)
        rowMid.addWidget(codePrompt)

        # create line edit for receiving a course number
        codeField = QLineEdit()
        codeField.setFixedSize(QSize(130, 20))
        codeField.textEdited.connect(self.updateCode)
        rowMid.addWidget(codeField)

        # add cancel button
        cancelButton = QPushButton("Cancel")
        cancelButton.setFixedSize(QSize(75, 24))
        cancelButton.clicked.connect(self.close) # close dialog when clicked
        rowBottom.addWidget(cancelButton)

        # add addCourse button
        addCourseButton = QPushButton("Add Course")
        addCourseButton.setFixedSize(QSize(75, 24))
        addCourseButton.clicked.connect(self.addCourse)
        rowBottom.addWidget(addCourseButton)

        # set dialog layout
        mainVBox.addLayout(rowTop)
        mainVBox.addLayout(rowMid)
        mainVBox.addLayout(rowBottom)
        self.setLayout(mainVBox)

    # store course name from the nameField
    def updateName(self, name):
        self.courseName = name

    # store course code from the codeField
    def updateCode(self, code):
        self.courseCode = code

    # add course to course list and close dialog
    def addCourse(self):
        self.sendCourse.emit(self.courseName, self.courseCode)
        self.close()

class AddItemsDlg(QWidget):
    def __init__(self):
        super().__init__() # inherit base class members

        # init dialog caption and dims
        self.setWindowTitle("Add Item")
        self.setFixedSize(QSize(300, 250))

        # create main dialog layout box
        mainLayout = QHBoxLayout(self)

        # create column layout boxes
        leftCol = QVBoxLayout()
        rightCol = QVBoxLayout()

        # first row
        labelClass = QLabel("Class:")
        labelClass.setFixedSize(QSize(130, 20))
        leftCol.addWidget(labelClass)
        nameField = QLineEdit()
        nameField.setFixedSize(QSize(130, 20))
        rightCol.addWidget(nameField)

        # second row
        labelDate = QLabel("Date:")
        labelDate.setFixedSize(QSize(130, 20))
        leftCol.addWidget(labelDate)
        presentDate = time.localtime() # default to current date
        datePicker = QDateTimeEdit(QDate(presentDate.tm_year, presentDate.tm_mon, presentDate.tm_mday))
        datePicker.setFixedSize(QSize(130, 20))
        rightCol.addWidget(datePicker)

        # third row
        labelDesc = QLabel("Item Description:")
        labelDesc.setFixedSize(QSize(130, 20))
        leftCol.addWidget(labelDesc)
        commentField = QLineEdit()
        commentField.setFixedSize(QSize(130, 20))
        rightCol.addWidget(commentField)

        # fourth row
        addItemButton = QPushButton("Add To List")
        addItemButton.setFixedSize(QSize(130, 20))
        leftCol.addWidget(addItemButton)
        exitAddItem = QPushButton("Exit")
        exitAddItem.setFixedSize(QSize(130, 20))
        rightCol.addWidget(exitAddItem)

        # init dialog layout
        mainLayout.addLayout(leftCol)
        mainLayout.addLayout(rightCol)
        self.setLayout(mainLayout)

# create application instance
application = QApplication([])

# create main window
mainWindow = MainWindow()

# display main window
mainWindow.show()

# run (start?) event loop
application.exec()
