# Library Management System

An end-to-end, full-stack web application designed to streamline library cataloging, user registration, book borrowing operations, multi-criteria book search, and advanced relational analytics. Built using Python (Flask) for backend routing and validation, MySQL for relational data persistence, and a refined editorial library interface with persistent light and dark mode support.

---

## Team & Project Information
* **Group Number:** Group 2

### Team Members
| Name | Student ID | Role |
| :--- | :--- | :--- |
| **Jana Alaa** | `2304024` | Full-Stack Developer, UI/UX & Validation Lead |
| **Salma Walid** | `2304018` | Full-Stack Developer, Database & Analytics Lead |

---

## Division of Responsibilities & Tasks

Tasks were collaboratively distributed to combine strong backend logic, clean frontend presentation, strict input validation, and relational database design:

### Jana Alaa
* **Authentication & Session Protection:** Implemented user registration (`/register`), login (`/login`), and logout (`/logout`) flows with session checks guarding library routes.
* **Editorial UI/UX & Theme Consistency:** Crafted a clean editorial library aesthetic (warm parchment and slate in light mode, deep slate-navy in dark mode) without clutter, keeping templates aligned with existing route filenames.
* **Strict Input Validation & Error Guards:** Built validation checks blocking empty required fields, negative IDs or prices, invalid years, inverted search price ranges, and numbers in author names while preventing false success states.
* **Filesystem & Upload Synchronization:** Added automatic removal of uploaded images on record deletion and safe fallbacks in `/library` when files in `static/uploads` are missing on disk.

### Salma Walid
* **Relational Database Architecture:** Structured MySQL tables (`users`, `book`, `author`, `publisher`, `category`, `member`, `loan`, `review`) and `book_details` views on `library_db` (`port=3307`) with primary and foreign key constraints.
* **Catalog CRUD & Search Filtering:** Developed PyMySQL queries for creating, reading, updating, and deleting authors and books, plus parameterized filtering in `/search_books`.
* **Reporting & Subquery Analytics:** Built analytical views and reports covering category stats, prolific authors, active/inactive loans, top borrowed titles/members, above-average pricing (`F2.1`), never-borrowed items (`F2.2`), category leaders (`F2.3`), active members/authors (`F2.4`), review ratings (`F2.5`), and country/people set operations (`F2.6`).
* **Data Integrity & Uniqueness Rules:** Enforced duplicate-ID and duplicate-username checks alongside parameterized SQL queries (`%s`) to protect against SQL injection.

---

## Key Features

* **User Authentication & Route Guards:** Credential verification, password length validation, session tracking, and redirects to `/login` for unauthenticated requests.
* **Editorial Light & Dark Mode:** Clean light and dark themes across library views, forms, tables, and report pages.
* **Server-Side Validation Guards:** Blocks invalid submissions before database writes occur and surfaces clear error alerts.
* **Parameterized Queries & Set Analytics:** Uses `%s` parameters across search and CRUD routes along with SQL aggregates, subqueries, `EXISTS`/`NOT EXISTS`, and `UNION`/`INTERSECT`/`EXCEPT` reports.
* **Upload & Filesystem Sync:** Stores uploaded images via `werkzeug.utils.secure_filename`, cleans up deleted files, and verifies file existence before rendering images.

---

## Tech Stack

* **Language:** Python 3.x
* **Framework:** Flask (Routing, Sessions, Flash Messaging, Jinja2 Templates)
* **Database:** MySQL Server / MySQL Workbench (`localhost`, `port=3307`, `library_db`)
* **Database Driver:** PyMySQL (`DictCursor`)
* **File Handling:** Werkzeug (`secure_filename`) & `static/uploads`
* **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript (Light/Dark Mode Toggle)
* **Tools:** Visual Studio Code, Python Virtual Environments (`venv`), Git & GitHub

---

## How the Code Works

1. **Database Layer (`library_db` on Port `3307`):** Stores users, books, authors, publishers, categories, members, loans, and reviews, enforcing relational integrity and views.
2. **Application Layer (`app_2.py` / `app.py`):** Connects via PyMySQL, validates form inputs, executes parameterized SQL queries, handles file uploads and cleanup, and manages user sessions.
3. **Presentation Layer (`templates/`):** Renders Jinja2 templates for authentication, library management, search, and analytical reports while preserving matching template filenames.

---

## Database Schema & Architecture

```sql
CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

CREATE TABLE IF NOT EXISTS users (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    username          VARCHAR(50) NOT NULL UNIQUE,
    email             VARCHAR(255) NOT NULL UNIQUE,
    password          VARCHAR(255) NOT NULL,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Core relational tables & views: author, publisher, category, book, member, loan, review, book_details.