import calendar
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from habits import get_batteries, get_today, read_googleSheet, get_current_completion, sheet_url

OUTPUT_PATH = Path(__file__).parent / "dashboard.png"
FONT_PATH = Path(__file__).parent / "fonts" / "Inter.ttf"

# Vertical layout in pixels
TITLE_Y = 70
WEEKDAY_Y = 145
FIRST_WEEK_Y = 215
WEEK_HEIGHT = 100     # leaves room for months that span 6 weeks
BATTERY_OFFSET = 42   # distance from a date down to its battery
CIRCLE_RADIUS = 24
COMPLETION_CIRCLE_RADIUS = 54
COMPLETION_CIRCLE_X = 520
COMPLETION_CIRCLE_Y = 735

def column_x(col: int) -> int:
    column_width = 600 / 7
    return int((col * column_width) + (column_width / 2))


def draw_battery(draw: ImageDraw.ImageDraw, x: int, y: int, symbols: str):
    if not symbols.strip():  # blank means today or a future day
        return

    segment_width, segment_height, gap = 13, 16, 3
    total_width = len(symbols) * segment_width + (len(symbols) - 1) * gap
    left = x - total_width // 2
    top = y - segment_height // 2

    for i, symbol in enumerate(symbols):
        segment_left = left + i * (segment_width + gap)
        draw.rectangle(
            (segment_left, top, segment_left + segment_width - 1, top + segment_height - 1),
            fill=0 if symbol == "▰" else 255,
            outline=0,
        )


def render_calendar(
    today: int,
    month: int,
    year: int,
    batteries: list[str],
    completion_percentage: float,
) -> Image.Image:
    # Create a white grayscale canvas
    image = Image.new("L", (600, 800), 255)

    # Get drawing context
    draw = ImageDraw.Draw(image)

    # Load fonts
    title_font = ImageFont.truetype(FONT_PATH, 40)
    weekday_font = ImageFont.truetype(FONT_PATH, 22)
    date_font = ImageFont.truetype(FONT_PATH, 28)
    completion_font = ImageFont.truetype(FONT_PATH, 32)

    # Draw month and year
    title = f"{calendar.month_name[month]} {year}"
    draw.text((300, TITLE_Y), title, font=title_font, fill=0, anchor="mm")

    # Draw weekday letters
    for col, letter in enumerate(["M", "T", "W", "T", "F", "S", "S"]):
        draw.text((column_x(col), WEEKDAY_Y), letter, font=weekday_font, fill=0, anchor="mm")

    # Draw dates, with a battery under each finished day
    for row, week in enumerate(calendar.monthcalendar(year, month)):
        y = FIRST_WEEK_Y + row * WEEK_HEIGHT

        for col, day in enumerate(week):
            if day == 0:  # outside this month
                continue

            x = column_x(col)
            draw.text((x, y), str(day), font=date_font, fill=0, anchor="mm")

            if day == today:
                draw.ellipse(
                    (x - CIRCLE_RADIUS, y - CIRCLE_RADIUS, x + CIRCLE_RADIUS, y + CIRCLE_RADIUS),
                    outline=0,
                    width=3,
                )

            draw_battery(draw, x, y + BATTERY_OFFSET, batteries[day - 1])

    draw.ellipse(
        (
            COMPLETION_CIRCLE_X - COMPLETION_CIRCLE_RADIUS,
            COMPLETION_CIRCLE_Y - COMPLETION_CIRCLE_RADIUS,
            COMPLETION_CIRCLE_X + COMPLETION_CIRCLE_RADIUS,
            COMPLETION_CIRCLE_Y + COMPLETION_CIRCLE_RADIUS,
        ),
        fill=255,
        outline=0,
        width=4,
    )
    draw.text(
        (COMPLETION_CIRCLE_X, COMPLETION_CIRCLE_Y),
        f"{completion_percentage:.0f}%",
        font=completion_font,
        fill=0,
        anchor="mm",
    )

    return image


def main():
    df, _ = read_googleSheet(sheet_url)
    current_date, current_day, current_month, current_year = get_today()

    batteries = get_batteries(df, current_date, current_month, current_year)
    completion_percentage = get_current_completion(df, current_day, current_month, current_year)

    image = render_calendar(
        current_day,
        current_month,
        current_year,
        batteries,
        completion_percentage,
    )
    image.save(OUTPUT_PATH)

if __name__ == "__main__":
    main()     

###Mode

##Meaning
# "L"    - Grayscale (black and white shades). The colour value ranges from 0 to 255.
   # 0 = Black, 255 = White, 128 = Middle grey
   # Black Background - image = Image.new("L", (600, 800), 0)
   # Grey Backgorund - image = image = Image.new("L", (600, 800), 128)

# "RGB"  - Red, Green, Blue. You provide three numbers: (Red, Green, Blue). Each number ranges from 0 to 255.
   # Red Background - image = Image.new("RGB", (600, 800), (255, 0, 0))

# "RGBA" - Red, Green, Blue, Transparency    

# ((left, top, right, bottom), fill=colour)
    #draw.rectangle((100, 100, 500, 120),fill=238)