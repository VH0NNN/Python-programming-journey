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

### CLI Library Management System (`07-projects/library_cli.py`)
A command-line library app with persistent storage using JSON.

**Features:**
- View books with numbered list, status, and borrower info
- Add books (with empty-input and duplicate-title checks)
- Remove, borrow, and return books by number (with input validation)
- Case-insensitive partial title search
- Automatic save/load using `books.json`

**Concepts Practiced:**
- Functions & reusable helper functions (`pick_book()`)
- Lists & dictionaries
- File I/O with `json` (`load` / `dump`)
- Loops (`while`, `for`, `enumerate`)
- Error handling (`try` / `except FileNotFoundError`, `ValueError`)

## How to Run
```bash
python 07-projects/library_cli.py