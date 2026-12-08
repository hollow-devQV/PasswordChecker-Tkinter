# PasswordChecker-Tkinter

## Why I built this

I've wanted to learn more Python recently and asked myself: *what could I build
that relates to cybersecurity and is useful, not just for me but for other people too?*

After some thinking, I settled on a password checker. I started with a
command-line version, but an interactive shell isn't very nice to look at or use.
I wanted a GUI, but instead of going the usual HTML and CSS route, I chose
Tkinter, which I'd never used before. It was a whole new experience.

## How it works

1. Enter a password in the text field.
2. The program checks it against the 10-million-entry common password list from
   [SecLists](https://github.com/danielmiessler/SecLists/blob/master/Passwords/Common-Credentials/Pwdb_top-10000000.txt).
3. It SHA-1 hashes the password and sends only the first 5 characters of the hash
   to the HaveIBeenPwned API (k-anonymity, so your password is never sent). The API
   returns all hash suffixes sharing that prefix.
4. The program searches that list locally for your hash and tells you whether the
   password has appeared in a known breach.

If the password isn't found in either source, the program checks whether it meets
the minimum requirements most companies enforce.

## Privacy

Passwords are never stored, logged, or sent over the network in full.

## Installation

Because of the upload limit, you'll need to download the SecList from here: [SecLists](https://github.com/danielmiessler/SecLists/blob/master/Passwords/Common-Credentials/Pwdb_top-10000000.txt).

After installing it, put the script and the wordlist in the same folder and then it's ready to be used.

## Future plans

- Implement a password generator that meets all requirements and has not been part of a breach
