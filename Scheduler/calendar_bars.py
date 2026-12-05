from datetime import date, timedelta
from PyQt5.QtGui import QBrush, QColor, QPen
from PyQt5.QtWidgets import QGraphicsItem
from calendar import monthrange

BAR_SIDE_PADDING = 3
BAR_TOP_OFFSET = 24
BAR_HEIGHT = 40
BAR_TEXT_PADDING = 2
BAR_LANE_GAP = 4
BAR_FILL_COLOR = "#CFE2FF"
DO_BY_DOT_COLOR = "#D32F2F"
DO_BY_DOT_SIZE = 10

def split_date_range(start_date: date, due_date: date, grid_start: date, week_count: int)-> list[tuple[int, int, int]]:
    """
    Purpose: Split and assignment's date range into one bar segment per week.
    Input: The assignments start and due dates, the grid's frist sunday, and the number of week rows
    Output: A list of (row, first_column, last_column) tupples with zero based indexes. 
    Assumptions: Grid starts on Sunday, has at least one week row, and includes both assignments
                 start and due dates when visible
    Author: Kevin Le
    """
    total_days = week_count * 7
    last_day_offset = total_days - 1
    grid_end = grid_start + timedelta(days=last_day_offset)

    visible_start = max(start_date, grid_start)
    visible_end = min(due_date, grid_end)

    if visible_start > visible_end:
        return []

    start_offset = (visible_start - grid_start).days
    end_offset = (visible_end - grid_start).days

    start_row = start_offset // 7
    start_column = start_offset % 7

    end_row = end_offset // 7
    end_column = end_offset % 7

    segments = []
    for row in range(start_row, end_row + 1):
        first_column = 0
        last_column = 6

        if row == start_row:
            first_column = start_column

        if row == end_row:
            last_column = end_column

        segment = (row, first_column, last_column)
        segments.append(segment)

    return segments

def first_visible_sunday(year: int, month: int) -> date:
    """
    Purpose: Find the date in the top left cell of the month grid
    Input: The year and month being displayed
    Output: The Sunday on or before the first day of the month
    Assumptions: The year and month form a valid date. Weeks start on Sunday
    Author: Kevin Le
    """
    first_of_month = date(year, month, 1)
    weekday = first_of_month.weekday()
    days_since_sunday = (weekday + 1) % 7
    offset = timedelta(days=days_since_sunday)
    return first_of_month - offset


def month_week_count(year: int, month: int) -> int:
    """
    Purpose: Calculate how many week rows are needed to display a month.
    Input: The year and month being displayed
    Output: The number of week rows from the first visible sunday through the week of the last day of
            month
    Assumptions: The year and month form a valid date. Weeks start on sunday
    Author: Kevin Le
    """
    month_info = monthrange(year, month)
    days_in_month = month_info[1]
    last_of_month = date(year, month, days_in_month)

    grid_start = first_visible_sunday(year, month)
    last_day_offset = (last_of_month - grid_start).days
    last_row = last_day_offset // 7

    return last_row + 1

def reserve_lane(
    lanes_by_row: dict[int, list[set[int]]],
    row: int,
    first_column: int,
    last_column: int,
) -> int:
    """
    Purpose: Assign a weekly bar segment to the first lane that fits.
    Input: Shared lane occupancy, a week row, and the segment's first and last columns.
    Output: The zero-based lane index. Updates its occupied columns in place.
    Assumptions: Rows and columns are zero-based, and both end columns are included.
    Author: Kevin Le
    """
    occupied_lanes = lanes_by_row.setdefault(row, [])
    segment_columns = set(range(first_column, last_column + 1))

    for lane, occupied_columns in enumerate(occupied_lanes):
        if occupied_columns.isdisjoint(segment_columns):
            occupied_columns.update(segment_columns)
            return lane

    occupied_lanes.append(segment_columns)
    return len(occupied_lanes) - 1


def draw_assignment_bars(
    scene, segments, day_width, day_height, header_height, assignment_name,
    grid_start: date, do_by_date: date,
    *, lanes_by_row: dict[int, list[set[int]]], hidden_by_row: dict[int, list[str]]
) -> list[QGraphicsItem]:
    """
    Purpose: Draw an assignment's weekly bars, title, and do-by marker.
    Input: The scene, weekly segments, grid dimensions, assignment name, do-by date,
        and shared lane occupancy.
    Output: A list of the bars, titles, and any do-by dot added to the scene.
    Assumptions: Segments use the supplied grid's Sunday-first coordinates.
        Share the same lane dictionary for all assignments in one calendar draw.
    Author: Kevin Le
    """
    do_by_offset = (do_by_date - grid_start).days
    do_by_row = do_by_offset // 7
    do_by_column = do_by_offset % 7

    dot_color = QColor(DO_BY_DOT_COLOR)
    dot_pen = QPen(dot_color)
    dot_brush = QBrush(dot_color)

    bar_items = []

    for row, first_column, last_column in segments:
        lane = reserve_lane(lanes_by_row, row, first_column, last_column)
        x = first_column * day_width + BAR_SIDE_PADDING
        row_top = header_height + row * day_height
        lane_height = BAR_HEIGHT + BAR_LANE_GAP
        lane_offset = lane * lane_height
        y = row_top + BAR_TOP_OFFSET + lane_offset

        row_bottom = row_top + day_height
        bar_bottom = y + BAR_HEIGHT + BAR_TEXT_PADDING

        if bar_bottom > row_bottom:
            hidden_names = hidden_by_row.setdefault(row, [])
            hidden_names.append(assignment_name)
            continue

        days_wide = last_column - first_column + 1
        total_padding = BAR_SIDE_PADDING * 2
        width = days_wide * day_width - total_padding

        bar = scene.addRect(x, y, width, BAR_HEIGHT)
        fill = QBrush(QColor(BAR_FILL_COLOR))
        bar.setBrush(fill)

        bar_items.append(bar)

        label = scene.addSimpleText(assignment_name)
        label_y = y + BAR_TEXT_PADDING
        label.setPos(x + BAR_SIDE_PADDING, label_y)
        bar_items.append(label)

        if row == do_by_row and first_column <= do_by_column <= last_column:
            cell_center = (do_by_column + 0.5) * day_width
            dot_x = cell_center - DO_BY_DOT_SIZE / 2
            dot_y = y + BAR_HEIGHT - DO_BY_DOT_SIZE - BAR_TEXT_PADDING

            dot = scene.addEllipse(
                dot_x, dot_y, DO_BY_DOT_SIZE, DO_BY_DOT_SIZE,
                dot_pen, dot_brush,
            )
            bar_items.append(dot)

    return bar_items

def draw_overflow_indicators(scene, hidden_by_row, day_height, header_height):
    """
    Purpose: Draw a "+N more" indicator for each week with hidden assignments.
    Input: The graphics scene, hidden assignment names grouped by week row,
        the height of each week row, and the calendar header height.
    Output: A list of the indicators added to the scene. Each indicator's
        tooltip lists the hidden assignments for that week.
    Assumptions: Week row indexes start at zero. Each row in hidden_by_row
        has at least one hidden assignment.
    Author: Kevin Le
    """
    indicators = []

    for row, names in hidden_by_row.items():
        row_top = header_height + row * day_height
        indicator = scene.addSimpleText(f"+{len(names)} more")
        indicator.setPos(BAR_SIDE_PADDING, row_top + BAR_TEXT_PADDING)
        indicator.setToolTip("\n".join(names))
        indicators.append(indicator)

    return indicators
