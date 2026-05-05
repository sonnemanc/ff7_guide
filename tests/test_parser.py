from parser import load_guide, extract_chapter_content, extract_chapters
import json

def test_load_guide_returns_string():
    text = load_guide("data/guide.txt")
    assert isinstance(text,str)
    assert len(text) > 0

def test_load_guide_contains_expected_content():
    text = load_guide("data/guide.txt")
    assert "{1}" in text

def test_extract_chapters():
    text = load_guide("data/guide.txt")
    result = json.loads(extract_chapters(text))
    assert "name" in result[1]
    assert result[1]["name"] == "The Reactor #1 raid"

def test_extract_chapter_one_content():
    text = load_guide("data/guide.txt")
    result = extract_chapter_content(text, 1)
    assert result is not None
    assert result.startswith("{1}")
    assert "CHECKLIST" in result
    assert "When you feel like you've had enough fun in the Train Graveyard, follow the rest\nof your team to the hideout." in result
