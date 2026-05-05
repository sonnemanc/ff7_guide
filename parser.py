import re
import json


# This first function retrieves the file text from the file and saves it to a variable.
# 'load_guide' takes a filepath and expects it to be a string.  The -> str means that this function will return a string.
# 'with' is a context manager that will close the file when its done. 
# 'open() will open a file in the filepath, 'r' opens it in read mode, the encoding ensures proper handling of text.
# 'as f' assigns the opened file to the variable 'f',
# returning f.read() will return all the text of the file.


def load_guide(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()
    

#This pattern matches any chapter header like {1}, {12}, etc.
# We'll use it throughout the parser, so define it once.
# 're' is tappping into Pythons regular expression module that I imported above.
# 're.compile()' creates a reusable pattern object.
# The pattern brokendown...
# r"" raw string
# \{ matches a literal '{'
# \d+ matches one of more digits

CHAPTER_HEADER_PATTERN = re.compile(r"\{\d+\}")


#The extract_chapters function will extract the Table of Contents in order to generate the selectable chapters for the Guide.

def extract_chapters(guide_text: str) -> str:
    # Isolate the "I) Walkthrough" block in the TOC (ends at "II)")
    toc_section = re.search(r'I\) Walkthrough:.*?\n(.*?)(?=\nII\))', guide_text, re.DOTALL)
    if not toc_section:
        return json.dumps([])

    chapters = [
        {"number": int(m.group(1)), "name": m.group(2).strip()}
        for m in re.finditer(r'\{(\d+)\}\s+(.+)', toc_section.group(1))
    ]
    return json.dumps(chapters)

# The extract_chapter_content function will return a chapters text based on the two args.  A string for guide_text, and an int for chapter_number.
# -> str | None means that this function will return a string or nothing.

def extract_chapter_content(guide_text: str, chapter_number: int) -> str | None:
    """
    Given the full guide text and a chapter number, return the raw text
    of that chapter — from its header up to (not including) the next
    chapter header, or end of file if it's the last chapter.

    Returns None if the chapter number isn't found.
    """
    # Find ALL chapter header matches that appear inside a box line (containing
    # '||'), which distinguishes real chapter headers from TOC entries.
    def is_real_header(match) -> bool:
        line_start = guide_text.rfind('\n', 0, match.start()) + 1
        line_end = guide_text.find('\n', match.start())
        if line_end == -1:
            line_end = len(guide_text)
        return '||' in guide_text[line_start:line_end]

    all_matches = [m for m in CHAPTER_HEADER_PATTERN.finditer(guide_text) if is_real_header(m)]

    # Find the specific match for our target chapter, e.g. "{3}"
    target_token = f"{{{chapter_number}}}"  # builds the string "{3}"
    target_match = None
    target_index = None  # its position in the all_matches list

    for i, match in enumerate(all_matches):
        if match.group() == target_token:
            target_match = match
            target_index = i
            break

    if target_match is None:
        return None  # chapter not found

    chapter_start = target_match.start()

    # If there's a next chapter match, end there. Otherwise, go to EOF.
    if target_index + 1 < len(all_matches):
        chapter_end = all_matches[target_index + 1].start()
    else:
        chapter_end = len(guide_text)

    return guide_text[chapter_start:chapter_end]