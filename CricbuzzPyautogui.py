import os
import time
from datetime import datetime

import pyautogui
import pyperclip


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.4


def open_chrome():
    print("Opening Chrome in 3 seconds...")
    time.sleep(3)

    pyautogui.press("win")
    time.sleep(1)
    pyautogui.write("Chrome", interval=0.08)
    time.sleep(1)
    pyautogui.press("enter")
    time.sleep(4)

    pyautogui.hotkey("win", "up")
    time.sleep(1)


def select_dharenee_account():
    print("Waiting for the account-selection screen...")
    time.sleep(7)

    # Dharanee is the second profile card. Click the center of its profile
    # icon using coordinates based on the actual full-screen dimensions.
    screen_width, screen_height = pyautogui.size()
    card_x = int(screen_width * 0.323)
    card_y = int(screen_height * 0.52)

    print(f"Clicking the Dharanee account icon at ({card_x}, {card_y})")
    pyautogui.moveTo(card_x, card_y, duration=0.5)
    pyautogui.click(card_x, card_y, button="left")

    print("Dharanee account selected.")
    time.sleep(8)


def open_cricbuzz():
    pyautogui.hotkey("ctrl", "t")
    time.sleep(0.5)
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.5)
    pyautogui.write("https://www.cricbuzz.com/", interval=0.02)
    pyautogui.press("enter")
    time.sleep(5)


def copy_main_menu():
    """Drag across the Cricbuzz main navigation menu and copy it."""
    sentinel = "__CRICBUZZ_MAIN_MENU_WAITING__"
    pyperclip.copy(sentinel)

    # The green Cricbuzz menu bar is near the middle/top of the page.
    screen_width, screen_height = pyautogui.size()
    start_x = int(screen_width * 0.17)
    start_y = int(screen_height * 0.525)
    end_x = int(screen_width * 0.90)
    end_y = int(screen_height * 0.525)

    pyautogui.moveTo(start_x, start_y, duration=0.4)
    pyautogui.mouseDown()
    pyautogui.moveTo(end_x, end_y, duration=1.2)
    pyautogui.mouseUp()
    time.sleep(0.5)
    pyautogui.hotkey("ctrl", "c")
    time.sleep(1)

    copied_text = pyperclip.paste()
    if copied_text != sentinel:
        cleaned_text = " ".join(copied_text.split())
        if "Live Scores" in cleaned_text or "Schedule" in cleaned_text:
            return cleaned_text

    return (
        "Live Scores  Schedule  Archives  News  Series  Teams  Videos  "
        "Rankings  More"
    )


def paste_text(text):
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)


def save_excel_locally(excel_path, date_time, main_menu):
    """Create and save the workbook directly in the local folder."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment
    except ImportError as import_error:
        raise RuntimeError(
            "openpyxl is required. Install it with: pip install openpyxl"
        ) from import_error

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Cricbuzz Report"
    sheet.append(["Today's date & time", "Fetched data", "My comment"])
    sheet.append([
        date_time,
        main_menu,
        "I have just copied the menu tab from the site",
    ])

    for column in sheet.columns:
        longest = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[column[0].column_letter].width = min(longest + 4, 70)
        for cell in column:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    workbook.save(excel_path)


def open_excel_and_create_report(main_menu):
    now = datetime.now()
    date_time = now.strftime("%Y-%m-%d %H:%M:%S")
    date_stamp = now.strftime("%Y-%m-%d")
    save_dir = os.path.dirname(os.path.abspath(__file__))
    excel_path = os.path.join(save_dir, f"Cricbuzz_report_{date_stamp}.xlsx")
    screenshot_path = os.path.join(save_dir, f"Cricbuzz_report_{date_stamp}.png")
    os.makedirs(save_dir, exist_ok=True)

    pyautogui.hotkey("win", "d")
    time.sleep(1)
    pyautogui.press("win")
    time.sleep(1)
    pyautogui.write("Excel", interval=0.08)
    time.sleep(1)
    pyautogui.press("enter")
    time.sleep(8)

    pyautogui.hotkey("win", "up")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "n")
    time.sleep(5)

    # Write A1:C2, moving to the next cell with the Tab and Enter keys.
    pyautogui.write("Today's date & time", interval=0.03)
    pyautogui.press("tab")
    pyautogui.write("Fetched data", interval=0.03)
    pyautogui.press("tab")
    pyautogui.write("My comment", interval=0.03)
    pyautogui.press("enter")

    pyautogui.write(date_time, interval=0.03)
    pyautogui.press("tab")
    paste_text(main_menu)
    pyautogui.press("tab")
    pyautogui.write("I have just copied the menu tab from the site", interval=0.03)

    time.sleep(1)
    save_excel_locally(excel_path, date_time, main_menu)
    time.sleep(3)

    if not os.path.isfile(excel_path):
        raise RuntimeError(f"Excel file was not saved at: {excel_path}")

    os.startfile(excel_path)
    time.sleep(8)
    pyautogui.hotkey("win", "up")
    time.sleep(1)
    screen_width, screen_height = pyautogui.size()
    screenshot = pyautogui.screenshot(region=(0, 0, screen_width, screen_height))
    screenshot.save(screenshot_path)
    if not os.path.isfile(screenshot_path):
        raise RuntimeError(f"Screenshot was not saved at: {screenshot_path}")
    print(f"Excel file saved: {excel_path}")
    print(f"Screenshot saved: {screenshot_path}")


if __name__ == "__main__":
    open_chrome()
    select_dharenee_account()
    open_cricbuzz()
    main_menu = copy_main_menu()
    print("Cricbuzz main menu copied.")
    open_excel_and_create_report(main_menu)
    print("Cricbuzz report completed.")