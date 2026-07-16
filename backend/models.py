import datetime
import bcrypt
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    
    # Relationship
    users = db.relationship('User', back_populates='role', lazy=True)
    
    def __repr__(self):
        return f"<Role {self.name}>"


class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    role = db.relationship('Role', back_populates='users')
    member = db.relationship('Member', back_populates='user', uselist=False, cascade="all, delete-orphan")
    librarian = db.relationship('Librarian', back_populates='user', uselist=False, cascade="all, delete-orphan")
    audit_logs = db.relationship('AuditLog', back_populates='user')
    
    # Track transactions issued/received by this staff user
    transactions_issued = db.relationship('BorrowTransaction', foreign_keys='BorrowTransaction.issued_by_id', back_populates='issued_by')
    transactions_received = db.relationship('BorrowTransaction', foreign_keys='BorrowTransaction.received_by_id', back_populates='received_by')

    def set_password(self, password):
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        self.password_hash = hashed.decode('utf-8')

    def check_password(self, password):
        password_bytes = password.encode('utf-8')
        hash_bytes = self.password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)

    def is_admin(self):
        return self.role.name == 'Admin'

    def is_librarian(self):
        return self.role.name == 'Librarian'

    def is_member(self):
        return self.role.name == 'Member'

    def __repr__(self):
        return f"<User {self.username}>"


class Member(db.Model):
    __tablename__ = 'members'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    membership_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    membership_type = db.Column(db.String(20), nullable=False)  # 'Student', 'Faculty', 'Guest'
    expiry_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Active', nullable=False)  # 'Active', 'Suspended'
    
    # Relationships
    user = db.relationship('User', back_populates='member')
    borrow_transactions = db.relationship('BorrowTransaction', back_populates='member', lazy=True)
    reservations = db.relationship('Reservation', back_populates='member', lazy=True)
    reviews = db.relationship('Review', back_populates='member', lazy=True)
    wishlist_items = db.relationship('Wishlist', back_populates='member', lazy=True)
    notifications = db.relationship('Notification', back_populates='member', lazy=True)

    def __repr__(self):
        return f"<Member {self.membership_number}>"


class Librarian(db.Model):
    __tablename__ = 'librarians'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    employee_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    department = db.Column(db.String(50), nullable=True)
    
    # Relationships
    user = db.relationship('User', back_populates='librarian')

    def __repr__(self):
        return f"<Librarian {self.employee_id}>"


class Author(db.Model):
    __tablename__ = 'authors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    biography = db.Column(db.Text, nullable=True)
    
    # Relationship
    books = db.relationship('Book', back_populates='author', lazy=True)

    def __repr__(self):
        return f"<Author {self.name}>"


class Publisher(db.Model):
    __tablename__ = 'publishers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=True)
    contact_number = db.Column(db.String(20), nullable=True)
    
    # Relationship
    books = db.relationship('Book', back_populates='publisher', lazy=True)

    def __repr__(self):
        return f"<Publisher {self.name}>"


class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    
    # Relationship
    books = db.relationship('Book', back_populates='category', lazy=True)

    def __repr__(self):
        return f"<Category {self.name}>"


class Book(db.Model):
    __tablename__ = 'books'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    isbn = db.Column(db.String(13), unique=True, nullable=False, index=True)
    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'), nullable=False)
    publisher_id = db.Column(db.Integer, db.ForeignKey('publishers.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    edition = db.Column(db.String(50), nullable=True)
    language = db.Column(db.String(50), default='English', nullable=False)
    shelf_location = db.Column(db.Integer, nullable=False)  # 1 to 10
    rack_location = db.Column(db.Integer, nullable=False)   # 1 to 5
    cover_image = db.Column(db.String(255), default='default_cover.png', nullable=False)
    total_copies = db.Column(db.Integer, default=0, nullable=False)
    available_copies = db.Column(db.Integer, default=0, nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    author = db.relationship('Author', back_populates='books')
    publisher = db.relationship('Publisher', back_populates='books')
    category = db.relationship('Category', back_populates='books')
    copies = db.relationship('BookCopy', back_populates='book', cascade="all, delete-orphan", lazy=True)
    reservations = db.relationship('Reservation', back_populates='book', cascade="all, delete-orphan", lazy=True)
    reviews = db.relationship('Review', back_populates='book', cascade="all, delete-orphan", lazy=True)
    wishlist_items = db.relationship('Wishlist', back_populates='book', cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f"<Book {self.title}>"


class BookCopy(db.Model):
    __tablename__ = 'book_copies'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    copy_number = db.Column(db.String(50), unique=True, nullable=False, index=True) # e.g. ISBN-001
    barcode = db.Column(db.String(50), unique=True, nullable=False, index=True)     # Barcode string
    qr_code_path = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), default='Available', nullable=False) # 'Available', 'Borrowed', 'Reserved', 'Damaged', 'Lost'
    
    # Relationships
    book = db.relationship('Book', back_populates='copies')
    borrow_transactions = db.relationship('BorrowTransaction', back_populates='book_copy', lazy=True)

    def __repr__(self):
        return f"<BookCopy {self.copy_number}>"


class BorrowTransaction(db.Model):
    __tablename__ = 'borrow_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    book_copy_id = db.Column(db.Integer, db.ForeignKey('book_copies.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    issue_date = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)
    return_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='Issued', nullable=False) # 'Issued', 'Returned', 'Overdue', 'Lost'
    issued_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    received_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Relationships
    book_copy = db.relationship('BookCopy', back_populates='borrow_transactions')
    member = db.relationship('Member', back_populates='borrow_transactions')
    issued_by = db.relationship('User', foreign_keys=[issued_by_id], back_populates='transactions_issued')
    received_by = db.relationship('User', foreign_keys=[received_by_id], back_populates='transactions_received')
    fine = db.relationship('Fine', uselist=False, back_populates='borrow_transaction', cascade="all, delete-orphan")

    def __repr__(self):
        return f"<BorrowTransaction {self.id}>"


class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    reservation_date = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    status = db.Column(db.String(20), default='Pending', nullable=False) # 'Pending', 'Fulfilled', 'Cancelled', 'Available'
    priority_index = db.Column(db.Integer, nullable=False)
    
    # Relationships
    book = db.relationship('Book', back_populates='reservations')
    member = db.relationship('Member', back_populates='reservations')

    def __repr__(self):
        return f"<Reservation {self.id}>"


class Fine(db.Model):
    __tablename__ = 'fines'
    
    id = db.Column(db.Integer, primary_key=True)
    borrow_transaction_id = db.Column(db.Integer, db.ForeignKey('borrow_transactions.id'), unique=True, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    reason = db.Column(db.String(50), default='Overdue', nullable=False) # 'Overdue', 'Damage', 'Lost'
    status = db.Column(db.String(20), default='Unpaid', nullable=False)  # 'Unpaid', 'Paid', 'Waived'
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    
    # Relationships
    borrow_transaction = db.relationship('BorrowTransaction', back_populates='fine')
    payments = db.relationship('Payment', back_populates='fine', cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f"<Fine {self.id}>"


class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    fine_id = db.Column(db.Integer, db.ForeignKey('fines.id'), nullable=False)
    amount_paid = db.Column(db.Numeric(10, 2), nullable=False)
    payment_date = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    payment_method = db.Column(db.String(20), nullable=False) # 'Cash', 'Card', 'Online'
    transaction_reference = db.Column(db.String(100), nullable=True)
    
    # Relationship
    fine = db.relationship('Fine', back_populates='payments')

    def __repr__(self):
        return f"<Payment {self.id}>"


class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False) # 1 to 5
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    
    # Relationships
    book = db.relationship('Book', back_populates='reviews')
    member = db.relationship('Member', back_populates='reviews')

    def __repr__(self):
        return f"<Review {self.id}>"


class Wishlist(db.Model):
    __tablename__ = 'wishlist'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    
    # Relationships
    book = db.relationship('Book', back_populates='wishlist_items')
    member = db.relationship('Member', back_populates='wishlist_items')

    def __repr__(self):
        return f"<Wishlist {self.id}>"


class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Sent', nullable=False) # 'Sent', 'Read'
    type = db.Column(db.String(30), nullable=False) # 'DueTomorrow', 'Overdue', 'FineGenerated', 'ReservationAvailable', 'MembershipExpiring'
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    
    # Relationship
    member = db.relationship('Member', back_populates='notifications')

    def __repr__(self):
        return f"<Notification {self.id}>"


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # System/cron actions can be Null
    action = db.Column(db.String(100), nullable=False) # 'BOOK_ADD', 'BOOK_EDIT', 'ISSUE', 'RETURN', etc.
    details = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    
    # Relationship
    user = db.relationship('User', back_populates='audit_logs')

    def __repr__(self):
        return f"<AuditLog {self.action} {self.id}>"
