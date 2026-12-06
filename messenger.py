import pywhatkit as kit
import os
import re


def validate_phone(phone):
    return bool(re.fullmatch(r"\+[1-9]\d{7,14}", phone))


def send_message(phone, message, media=""):
    if not validate_phone(phone):
        raise ValueError("Invalid phone number")

    if media:
        if not os.path.isfile(media):
            raise FileNotFoundError("Image not found")

        kit.sendwhats_image(
            receiver=phone,
            img_path=media,
            caption=message,
            wait_time=25,
            tab_close=True,
            close_time=5
        )
    else:
        kit.sendwhatmsg_instantly(
            phone_no=phone,
            message=message,
            wait_time=25,
            tab_close=True,
            close_time=5
        )