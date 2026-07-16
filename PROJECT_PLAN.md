# Smart Library Management System - Project Plan

This document outlines the architecture, database schema, and ordered execution phases for building the Smart Library Management System.

---

## Directory Structure

```text
LMS/
├── backend/
│   ├── __init__.py           # Flask app factory
│   ├── auth.py               # Authentication & authorization routes/handlers
│   ├── models.py             # SQLAlchemy database models
│   ├── routes/
│   │   ├── admin.py          # Admin-specific endpoints and dashboards
│   │   ├── librarian.py      # Librarian-specific workflows (issue/return)
│   │   ├── member.py         # Member-specific actions (wishlist, reviews)
│   │   ├── catalog.py        # Shared catalog search and detail routes
│   │   ├── assistant.py      # Rule-based library assistant chatbot
│   │   └── reports.py        # PDF & Excel export and reporting
│   ├── utils/
│   │   ├── barcode_qr.py     # QR and Barcode generation helpers
│   │   ├── mailer.py         # Flask-Mail integration for notifications
│   │   └── forecasting.py    # Demand forecasting algorithm (Moving Average/Linear Trend)
│   └── config.py             # App configurations (loaded from .env)
├── frontend/
│   ├── templates/            # HTML templates organized by layout/role
│   │   ├── base.html
│   │   ├── auth/
│   │   │   └── login.html
│   │   ├── admin/
│   │   │   └── dashboard.html
│   │   ├── librarian/
│   │   │   ├── dashboard.html
│   │   │   └── issue_return.html
│   │   ├── member/
│   │   │   ├── dashboard.html
│   │   │   └── shelf_map.html
│   │   └── shared/
│   │       ├── catalog.html
│   │       └── assistant.html
│   └── static/               # CSS, JS, and UI images
│       ├── css/
│       │   └── style.css
│       └── js/
│           ├── app.js
│           └── shelf_map.js
├── database/
│   ├── schema.sql            # Raw SQL DDL for backup/reference
│   └── seed.py               # Script to seed roles, admin, dummy books, members, logs
├── uploads/                  # Upload directories (excluded from git)
│   ├── covers/               # Book cover images
│   ├── barcodes/             # Generated barcodes
│   └── qrcodes/              # Generated QR codes
├── .env                      # Environment variables and secrets
├── requirements.txt          # Python dependencies
└── run.py                    # Entry point for the Flask server
```

---

## Database Schema (SQLAlchemy & MySQL/SQLite)

The database schema is designed with clear relationships, indexes, and primary/foreign keys to ensure relational integrity and high performance.

```mermaid
erDiagram
    Users ||--o| Roles : "has"
    Users ||--o| Members : "is a"
    Users ||--o| Librarians : "is a"
    Users ||--o{ AuditLogs : "triggers"
    Books ||--o{ BookCopies : "has"
    Books }o--|| Authors : "written by"
    Books }o--|| Publishers : "published by"
    Books }o--|| Categories : "classified in"
    BookCopies ||--o{ BorrowTransactions : "borrowed in"
    Members ||--o{ BorrowTransactions : "borrows"
    Members ||--o{ Reservations : "reserves"
    Books ||--o{ Reservations : "reserved"
    BorrowTransactions ||--o| Fines : "incurs"
    Fines ||--o{ Payments : "paid by"
    Members ||--o{ Reviews : "writes"
    Books ||--o{ Reviews : "reviewed in"
    Members ||--o{ Wishlist : "saves to"
    Books ||--o{ Wishlist : "saved in"
    Members ||--o{ Notifications : "receives"
```

### Table Definitions & Column Details

1. **Roles**
   - `id`: INT (Primary Key, Auto Increment)
   - `name`: VARCHAR(20) (Unique, Not Null) - `'Admin'`, `'Librarian'`, `'Member'`
   - `description`: VARCHAR(255)

2. **Users**
   - `id`: INT (Primary Key, Auto Increment)
   - `username`: VARCHAR(50) (Unique, Not Null, Index)
   - `email`: VARCHAR(100) (Unique, Not Null, Index)
   - `password_hash`: VARCHAR(255) (Not Null)
   - `role_id`: INT (Foreign Key referencing `Roles.id`, Not Null)
   - `created_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)
   - `updated_at`: TIMESTAMP (Default CURRENT_TIMESTAMP, On Update CURRENT_TIMESTAMP)
   - `is_active`: BOOLEAN (Default True)

3. **Members**
   - `id`: INT (Primary Key, Auto Increment)
   - `user_id`: INT (Foreign Key referencing `Users.id`, Unique, Not Null)
   - `membership_number`: VARCHAR(20) (Unique, Not Null, Index) - e.g., `MEM-2026-0001`
   - `membership_type`: VARCHAR(20) (Not Null) - `'Student'`, `'Faculty'`, `'Guest'`
   - `expiry_date`: DATE (Not Null)
   - `status`: VARCHAR(20) (Default `'Active'`) - `'Active'`, `'Suspended'`

4. **Librarians**
   - `id`: INT (Primary Key, Auto Increment)
   - `user_id`: INT (Foreign Key referencing `Users.id`, Unique, Not Null)
   - `employee_id`: VARCHAR(20) (Unique, Not Null, Index) - e.g., `EMP-2026-0001`
   - `department`: VARCHAR(50)

5. **Authors**
   - `id`: INT (Primary Key, Auto Increment)
   - `name`: VARCHAR(100) (Not Null, Index)
   - `biography`: TEXT

6. **Publishers**
   - `id`: INT (Primary Key, Auto Increment)
   - `name`: VARCHAR(100) (Not Null)
   - `address`: TEXT
   - `contact_number`: VARCHAR(20)

7. **Categories**
   - `id`: INT (Primary Key, Auto Increment)
   - `name`: VARCHAR(50) (Unique, Not Null, Index)
   - `description`: TEXT

8. **Books**
   - `id`: INT (Primary Key, Auto Increment)
   - `title`: VARCHAR(255) (Not Null, Index)
   - `isbn`: VARCHAR(13) (Unique, Not Null, Index)
   - `author_id`: INT (Foreign Key referencing `Authors.id`, Not Null)
   - `publisher_id`: INT (Foreign Key referencing `Publishers.id`, Not Null)
   - `category_id`: INT (Foreign Key referencing `Categories.id`, Not Null)
   - `edition`: VARCHAR(50)
   - `language`: VARCHAR(50) (Default `'English'`)
   - `shelf_location`: INT (Not Null) - Physical shelf number (1-10)
   - `rack_location`: INT (Not Null) - Physical rack/tier level (1-5)
   - `cover_image`: VARCHAR(255) (Default `'default_cover.png'`)
   - `total_copies`: INT (Default 0)
   - `available_copies`: INT (Default 0)
   - `description`: TEXT
   - `created_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)

9. **BookCopies**
   - `id`: INT (Primary Key, Auto Increment)
   - `book_id`: INT (Foreign Key referencing `Books.id`, Not Null)
   - `copy_number`: VARCHAR(50) (Unique, Not Null, Index) - e.g., `ISBN-001`, `ISBN-002`
   - `barcode`: VARCHAR(50) (Unique, Not Null, Index) - Used for scan validation
   - `qr_code_path`: VARCHAR(255)
   - `status`: VARCHAR(20) (Default `'Available'`) - `'Available'`, `'Borrowed'`, `'Reserved'`, `'Damaged'`, `'Lost'`

10. **BorrowTransactions**
    - `id`: INT (Primary Key, Auto Increment)
    - `book_copy_id`: INT (Foreign Key referencing `BookCopies.id`, Not Null)
    - `member_id`: INT (Foreign Key referencing `Members.id`, Not Null)
    - `issue_date`: TIMESTAMP (Default CURRENT_TIMESTAMP)
    - `due_date`: TIMESTAMP (Not Null)
    - `return_date`: TIMESTAMP (Nullable)
    - `status`: VARCHAR(20) (Default `'Issued'`) - `'Issued'`, `'Returned'`, `'Overdue'`, `'Lost'`
    - `issued_by_id`: INT (Foreign Key referencing `Users.id`, Not Null) - Admin/Librarian ID
    - `received_by_id`: INT (Foreign Key referencing `Users.id`, Nullable) - Admin/Librarian ID

11. **Reservations**
    - `id`: INT (Primary Key, Auto Increment)
    - `book_id`: INT (Foreign Key referencing `Books.id`, Not Null)
    - `member_id`: INT (Foreign Key referencing `Members.id`, Not Null)
    - `reservation_date`: TIMESTAMP (Default CURRENT_TIMESTAMP)
    - `status`: VARCHAR(20) (Default `'Pending'`) - `'Pending'`, `'Fulfilled'`, `'Cancelled'`, `'Available'`
    - `priority_index`: INT (Not Null) - Queue position tracking

12. **Fines**
    - `id`: INT (Primary Key, Auto Increment)
    - `borrow_transaction_id`: INT (Foreign Key referencing `BorrowTransactions.id`, Not Null, Unique)
    - `amount`: DECIMAL(10,2) (Not Null)
    - `reason`: VARCHAR(50) (Default `'Overdue'`) - `'Overdue'`, `'Damage'`, `'Lost'`
    - `status`: VARCHAR(20) (Default `'Unpaid'`) - `'Unpaid'`, `'Paid'`, `'Waived'`
    - `created_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)

13. **Payments**
    - `id`: INT (Primary Key, Auto Increment)
    - `fine_id`: INT (Foreign Key referencing `Fines.id`, Not Null)
    - `amount_paid`: DECIMAL(10,2) (Not Null)
    - `payment_date`: TIMESTAMP (Default CURRENT_TIMESTAMP)
    - `payment_method`: VARCHAR(20) (Not Null) - `'Cash'`, `'Card'`, `'Online'`
    - `transaction_reference`: VARCHAR(100) (Nullable)

14. **Reviews**
    - `id`: INT (Primary Key, Auto Increment)
    - `book_id`: INT (Foreign Key referencing `Books.id`, Not Null)
    - `member_id`: INT (Foreign Key referencing `Members.id`, Not Null)
    - `rating`: INT (Not Null) - 1 to 5 stars
    - `comment`: TEXT
    - `created_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)

15. **Wishlist**
    - `id`: INT (Primary Key, Auto Increment)
    - `book_id`: INT (Foreign Key referencing `Books.id`, Not Null)
    - `member_id`: INT (Foreign Key referencing `Members.id`, Not Null)
    - `added_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)

16. **Notifications**
    - `id`: INT (Primary Key, Auto Increment)
    - `member_id`: INT (Foreign Key referencing `Members.id`, Not Null)
    - `title`: VARCHAR(100) (Not Null)
    - `message`: TEXT (Not Null)
    - `status`: VARCHAR(20) (Default `'Sent'`) - `'Sent'`, `'Read'`
    - `type`: VARCHAR(30) (Not Null) - `'DueTomorrow'`, `'Overdue'`, `'FineGenerated'`, `'ReservationAvailable'`, `'MembershipExpiring'`
    - `created_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)

17. **AuditLogs**
    - `id`: INT (Primary Key, Auto Increment)
    - `user_id`: INT (Foreign Key referencing `Users.id`, Nullable) - System actions can be Null
    - `action`: VARCHAR(100) (Not Null) - e.g., `'BOOK_ADD'`, `'BOOK_EDIT'`, `'ISSUE'`, `'RETURN'`, `'FINE_PAY'`, `'LOGIN_SUCCESS'`
    - `details`: TEXT (Not Null)
    - `ip_address`: VARCHAR(45)
    - `created_at`: TIMESTAMP (Default CURRENT_TIMESTAMP)

---

## Ordered Development Phases

### Phase 1: Database Setup and Core Configurations
- **Goal**: Initialize SQLite/MySQL database via SQLAlchemy, seed core roles/admin/librarians, set up project folders.
- **Tasks**:
  - Configure `.env` and `backend/config.py`.
  - Implement models in `backend/models.py`.
  - Create database creation and seeding script `database/seed.py`.
  - Validate database creation by running migrations/seeding.

### Phase 2: Authentication, Authorization & Session Management
- **Goal**: Implement User Login/Logout/Registration with role permissions, session expiration, and bcrypt password hashing.
- **Tasks**:
  - Implement login using Flask-Login and bcrypt.
  - Setup role decorators for permission checking (`@admin_required`, `@librarian_required`).
  - Create UI for Login and dashboards for Admin, Librarian, Member.
  - Test session timeout (e.g., 15 minutes of inactivity).

### Phase 3: Book & Catalog Management
- **Goal**: Implement CRUD workflows for Authors, Publishers, Categories, Books, and Book Copies with QR/Barcode generation.
- **Tasks**:
  - Backend API & routes for CRUD operations.
  - Dynamic dropdown forms with search.
  - Cover image uploads (validated file type/size).
  - Copy generator: automatically create unique barcodes/QR codes on disk and save records using `qrcode` and `python-barcode`.
  - Admin/Librarian catalog dashboards and Member catalog search UI.

### Phase 4: Member Management
- **Goal**: Admin panel for Member registration, activation/suspension, and expiry dates.
- **Tasks**:
  - Member activation toggle & status tracking.
  - Expiry checking mechanism.
  - UI to list all members, their borrow history, active fines, and status.

### Phase 5: Issue & Return Workflow & Fine System
- **Goal**: Issue/return books by entering or scanning QR/barcode, auto-calculating due dates, and generating overdue fines or manual fees (damage/lost).
- **Tasks**:
  - Barcode lookup engine for BookCopies.
  - Issue workflow: verify member status, verify copy status, compute due date (configurable borrow period by member type).
  - Return workflow: check date, auto-calculate overdue fines (₹5/day), support additional damage/lost fees.
  - Update Book copy status and available/total copies.
  - Audit logging of all transactions.

### Phase 6: Reservation System & Queue Management
- **Goal**: Allow members to reserve unavailable books, join a waiting queue, and auto-notify them when a copy returns.
- **Tasks**:
  - Reservation table with queued priority.
  - In return flow: check if a reservation is pending for the book. If yes, transition copy to `'Reserved'`, set reservation status to `'Available'`, and notify the first queued member.
  - Expiration of reservations (e.g., cancel reservation if not picked up in 48 hours).

### Phase 7: Automated Notifications System
- **Goal**: Integrate Flask-Mail and create background task trigger mechanisms for notification emails.
- **Tasks**:
  - Setup SMTP client inside backend config.
  - Write email templates for `DueTomorrow`, `Overdue`, `FineGenerated`, `ReservationAvailable`, `MembershipExpiring`.
  - Create a trigger command/cron route to check database and send these emails daily.

### Phase 8: Reports, Analytics & Exports
- **Goal**: Dynamic reports panel for Admin/Librarians showing daily/monthly/yearly metrics and exports.
- **Tasks**:
  - PDF report generator using `ReportLab` (issue/return history, fine collection, inventory audit).
  - CSV/Excel export using `Pandas` and `openpyxl`.
  - Analytics visual dashboard with Chart.js (most active categories, borrow trends, payment collections).

### Phase 9: Reviews, Wishlist & Shared Catalog Enhancements
- **Goal**: Member interactive elements for ratings, detailed reviews, and wishlists.
- **Tasks**:
  - Add review form in book details page.
  - Add to wishlist / remove from wishlist toggles.
  - Average rating calculations displayed in search list.

### Phase 10: Differentiating Feature #1: Interactive Visual Shelf/Rack Map
- **Goal**: Interactive SVG/Grid map representing the library's physical layout where searching a book highlights its shelf/rack coordinates.
- **Tasks**:
  - Create visual SVG map in HTML representing 10 shelves and 5 rack levels each.
  - Interactive searching: selecting a book focuses the diagram on its specific `shelf_location` and `rack_location` with dynamic pulse animation.
  - Implement filter parameters for categories and map coordinates.

### Phase 11: Differentiating Feature #2: Demand-Forecast Dashboard
- **Goal**: Explainable analytics page using past transaction history to forecast future book/category demands.
- **Tasks**:
  - Implement a 3-month Simple Moving Average (SMA) and Linear Regression Trend algorithm in Python.
  - Compare category borrow counts month-over-month.
  - Display demand trends in Chart.js with text box explaining math behind the forecast.

### Phase 12: Rule-Based Library Assistant
- **Goal**: A chat interface for members that parses natural queries using rules/regex and queries the database for actual results.
- **Tasks**:
  - Implement backend rule parser: regex/patterns matching keywords like "available", "due", "fine", "recommend".
  - Perform SQL queries for queries like "Is Harry Potter available?", "When is my book due?", "How much fine do I have?".
  - Return styled chat messages in the UI.

---

## Verification Plan

### Automated Verification
- We will construct unit tests for Flask authentication, roles, copy issue/return mechanics, fine calculations, and assistant queries using `unittest` or `pytest`.
- Run tests: `python -m unittest discover -s backend/tests/` (to be set up during execution).

### Manual Verification
- We will run the local development server `python run.py`.
- We will use the browser tool to load dashboard pages, perform actions, and ensure AJAX calls succeed with visually stunning layouts.
