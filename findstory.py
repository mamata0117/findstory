"""findstory: hide a secret story inside a picture."""

import base64
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from PIL import Image, ImageOps

MARK = "FINDSTORY"  # hidden first, so we can recognise our own pictures
MARK_BITS = len(MARK) * 8
LENGTH_BITS = 32  # space for a number that says how long the secret is
SALT_LETTERS = 24  # 16 random bytes become 24 letters in base64


class StoryError(Exception):
    """A problem we can explain to the user in simple words."""


# ---------- Step 1: text and bits ----------

def text_to_bits(text):
    """Turn text into a string of 0s and 1s, 8 for each byte."""
    data = text.encode("utf-8")
    bits = ""
    for byte in data:
        bits += format(byte, "08b")
    return bits


def bits_to_text(bits):
    """Turn a string of 0s and 1s back into text."""
    numbers = []
    for start in range(0, len(bits), 8):
        group = bits[start:start + 8]
        numbers.append(int(group, 2))
    data = bytes(numbers)
    return data.decode("utf-8")


# ---------- Step 2: hide and find text in a picture ----------

def open_picture(path):
    try:
        image = Image.open(path)
        image.load()
        return image
    except FileNotFoundError:
        raise StoryError(f"File not found: {path}")
    except OSError:
        raise StoryError(f"This file is not a picture I can open: {path}")


def hide_text(picture_path, text, new_path):
    """Hide text in the last bit of each colour and save a new PNG."""
    new_path = Path(new_path)
    if not new_path.name:
        raise StoryError("Please choose a name for the new picture.")
    new_path = new_path.with_suffix(".png")
    if new_path.exists():
        raise StoryError(f"{new_path} already exists. Choose a new name.")

    # Phone photos can be stored sideways, so turn them the right way up.
    original = ImageOps.exif_transpose(open_picture(picture_path))
    colours = bytearray(original.convert("RGB").tobytes())

    secret = text_to_bits(text)
    length = format(len(secret), f"0{LENGTH_BITS}b")
    bits = text_to_bits(MARK) + length + secret
    if len(bits) > len(colours):
        raise StoryError("The story is too long for this picture. "
                         "Use a bigger picture or a shorter story.")

    for position, bit in enumerate(bits):
        # Clear the last bit, then put our bit there.
        colours[position] = (colours[position] & 0b11111110) | int(bit)

    result = Image.frombytes("RGB", original.size, bytes(colours))
    if original.has_transparency_data:
        result.putalpha(original.convert("RGBA").getchannel("A"))
    # The colour profile keeps the colours looking the same on screen.
    profile = None
    if original.mode in ("RGB", "RGBA", "P"):
        profile = original.info.get("icc_profile")
    try:
        result.save(new_path, icc_profile=profile)
    except OSError:
        raise StoryError(f"Could not save the picture here: {new_path}")
    return new_path


def find_text(picture_path):
    """Read the hidden text back out of a picture."""
    colours = open_picture(picture_path).convert("RGB").tobytes()

    def read_bits(start, count):
        return "".join(str(colour & 1) for colour in colours[start:start + count])

    start = MARK_BITS + LENGTH_BITS
    if len(colours) < start or read_bits(0, MARK_BITS) != text_to_bits(MARK):
        raise StoryError("There is no hidden story in this picture.")
    length = int(read_bits(MARK_BITS, LENGTH_BITS), 2)
    return bits_to_text(read_bits(start, length))


# ---------- Step 3: password and encryption ----------

def make_key(password, salt):
    """Turn a password into a key. It is slow on purpose, to stop guessing."""
    scrypt = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1)
    return base64.urlsafe_b64encode(scrypt.derive(password.encode("utf-8")))


def lock(story, password):
    """Encrypt the story. The salt is not secret, so it goes in front."""
    salt = os.urandom(16)
    locked = Fernet(make_key(password, salt)).encrypt(story.encode("utf-8"))
    return base64.urlsafe_b64encode(salt).decode() + locked.decode()


def unlock(secret, password):
    """Decrypt the story. Fernet notices if the password is wrong."""
    salt = base64.urlsafe_b64decode(secret[:SALT_LETTERS])
    key = make_key(password, salt)
    return Fernet(key).decrypt(secret[SALT_LETTERS:]).decode("utf-8")


# ---------- The two things the menu and the window use ----------

def hide_story(picture_path, story, password, new_path):
    if not story.strip():
        raise StoryError("Please write a story first.")
    if not password:
        raise StoryError("Please type a password.")
    return hide_text(picture_path, lock(story, password), new_path)


def find_story(picture_path, password):
    try:
        return unlock(find_text(picture_path), password)
    except (InvalidToken, ValueError):
        raise StoryError("Wrong password, or the picture was changed.")
