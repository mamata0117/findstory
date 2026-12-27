# findstory

Hides a secret story inside a picture, using Python. Only someone with the
password can read it.

## Set up (Windows)

You need Python 3. Download this project, open a terminal in its folder and run:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Use it

```
.venv\Scripts\python window.py
```

This opens the window. For a text menu instead, run `menu.py` the same way.

**Try the demo:** choose `demo_secret.png`, type the password `mountain123`
and click **Find a story**.

## How it works

1. The password and some random data (the *salt*) are turned into a key with
   scrypt, which is slow on purpose so that guessing passwords is hard.
2. Fernet, from the `cryptography` library, encrypts the story with that key.
3. The encrypted story becomes 0s and 1s.
4. Each 0 or 1 replaces the last bit of one colour value in the picture. A
   colour changes by 1 out of 255 at most, which the eye can't see.

## Good to know

- The new picture is always a PNG. Your original is never overwritten.
- Send the new picture as a **file**. Apps that turn it into a JPG or resize it
  destroy the story.
- If you forget the password, the story can't be recovered.
- The password protects the story. Special tools may still be able to tell that
  *something* is hidden in the picture.

## Files

| File | What it does |
|---|---|
| `findstory.py` | Hides, finds, encrypts and decrypts |
| `menu.py` | The text menu |
| `window.py` | The window |
| `make_demo.py` | Makes the two demo pictures |
| `test_findstory.py` | The tests |

## Run the tests

```
.venv\Scripts\python -m unittest
```
