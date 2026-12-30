# Python Programming Journey

My hands-on journey learning Python by building practical projects—progressing from fundamentals to APIs, databases, machine learning, and full development.

## Learning Roadmap
- [x] **01 - Fundamentals** (variables, input, conditionals, loops, functions)
- [ ] **APIs & Automation**
- [ ] **Databases**
- [ ] **Machine Learning**
- [ ] **Development**
- [x] **07 - Projects**

## Completed Projects

### CLI Library Management System (`07-projects/02-apis-and-automation/library_cli.py`)
A command-line library app with persistent SQLite storage (`library.db`) and live Open Library API lookup.

**Features:**
- Bordered terminal menu with live catalog stats (`Total | Available | Borrowed`)
- View books with optional status filter (`All`, `Available`, `Borrowed`)
- Add books via Open Library API lookup (with duplicate-title detection)
- Remove (with confirmation), borrow, and return books with `0` to cancel
- Case-insensitive title and author search using SQL `LIKE`
- Persistent SQLite storage with script-relative `library.db` path and context managers

**Concepts Practiced:**
- SQLite CRUD (`CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`) & parameterized `?` queries
- HTTP API calls with `requests` (`timeout`, `RequestException` handling)
- Reusable helper functions (`pick_book()`, `display_book_list()`)
- Entry-point guards (`if __name__ == "__main__":`) and graceful `Ctrl+C` exit

## How to Run
```bash
pip install -r requirements.txt
python 07-projects/02-apis-and-automation/library_cli.py
```