import os
import datetime
import sys

# Add backend directory to sys.path so we can import from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import create_app, db
from backend.models import Role, User, Member, Librarian, Author, Publisher, Category, Book, BookCopy, AuditLog
from backend.utils.barcode_qr import generate_qr, generate_barcode

def seed_database(force_reset=False):
    app = create_app()
    with app.app_context():
        # Check if database is already seeded unless force_reset is specified
        if not force_reset:
            # Check if Roles table is populated
            try:
                roles_exist = Role.query.first() is not None
                if roles_exist:
                    print("Database appears to have existing data. Skipping seed. Use force reset if you want to overwrite.")
                    return
            except Exception as e:
                print("Database tables do not exist. Creating tables...")
        
        # Safe to create/recreate
        if force_reset:
            print("Resetting database...")
            db.drop_all()
        
        db.create_all()
        print("Database schema created successfully.")

        # 1. Seed Roles
        admin_role = Role(name='Admin', description='System Administrator with full access rights')
        librarian_role = Role(name='Librarian', description='Library staff with checkout/checkin and inventory management rights')
        member_role = Role(name='Member', description='Library member who can search books, reserve, and review')
        
        db.session.add_all([admin_role, librarian_role, member_role])
        db.session.commit()
        print("Roles seeded.")

        # 2. Seed Users
        admin_user = User(username='admin', email='admin@library.com', role_id=admin_role.id)
        admin_user.set_password('adminpassword')
        
        lib_user = User(username='librarian', email='librarian@library.com', role_id=librarian_role.id)
        lib_user.set_password('librarianpassword')
        
        member_user = User(username='member', email='member@library.com', role_id=member_role.id)
        member_user.set_password('memberpassword')
        
        db.session.add_all([admin_user, lib_user, member_user])
        db.session.commit()
        print("Users seeded.")

        # 3. Seed Librarian Detail
        librarian_detail = Librarian(
            user_id=lib_user.id,
            employee_id='EMP-2026-0001',
            department='Circulation'
        )
        db.session.add(librarian_detail)
        
        # 4. Seed Member Detail
        member_detail = Member(
            user_id=member_user.id,
            membership_number='MEM-2026-0001',
            membership_type='Student',
            expiry_date=datetime.date(2027, 12, 31),
            status='Active'
        )
        db.session.add(member_detail)
        db.session.commit()
        print("Librarian and Member details seeded.")

        # 5. Seed Catalog Taxonomies (Categories, Authors, Publishers)
        categories = {
            'CS': Category(name='Computer Science', description='Books on Programming, Algorithms, and Software Engineering'),
            'Fiction': Category(name='Fiction', description='Literature, novels, and fantasy books'),
            'Science': Category(name='Science', description='Physics, biology, and general science texts'),
            'Biography': Category(name='Biography', description='Biographies and autobiographies of notable figures')
        }
        db.session.add_all(categories.values())

        authors = {
            'Knuth': Author(name='Donald Knuth', biography='Author of The Art of Computer Programming'),
            'Rowling': Author(name='J.K. Rowling', biography='Author of the Harry Potter fantasy series'),
            'Einstein': Author(name='Albert Einstein', biography='Theoretical physicist who developed relativity theory'),
            'Isaacson': Author(name='Walter Isaacson', biography='American writer and biographer')
        }
        db.session.add_all(authors.values())

        publishers = {
            'AW': Publisher(name='Addison-Wesley', address='Boston, MA', contact_number='+1-617-555-0199'),
            'Bloomsbury': Publisher(name='Bloomsbury Publishing', address='London, UK', contact_number='+44-20-7631-5600'),
            'Princeton': Publisher(name='Princeton University Press', address='Princeton, NJ', contact_number='+1-609-258-4900'),
            'SS': Publisher(name='Simon & Schuster', address='New York, NY', contact_number='+1-212-698-7000')
        }
        db.session.add_all(publishers.values())
        db.session.commit()
        print("Catalog taxonomies seeded.")

        # 6. Seed Books and Book Copies (with Barcode & QR code generation)
        upload_dir = app.config['UPLOAD_FOLDER']
        
        books_data = [
            {
                'title': 'The Art of Computer Programming, Vol 1',
                'isbn': '9780201896831',
                'author': authors['Knuth'],
                'publisher': publishers['AW'],
                'category': categories['CS'],
                'edition': '3rd Edition',
                'language': 'English',
                'shelf_location': 1,
                'rack_location': 2,
                'copies_count': 2,
                'description': 'Fundamental algorithms textbook.'
            },
            {
                'title': 'Harry Potter and the Sorcerer\'s Stone',
                'isbn': '9780439708180',
                'author': authors['Rowling'],
                'publisher': publishers['Bloomsbury'],
                'category': categories['Fiction'],
                'edition': '1st Edition',
                'language': 'English',
                'shelf_location': 3,
                'rack_location': 4,
                'copies_count': 3,
                'description': 'The first book in the Harry Potter series.'
            },
            {
                'title': 'Relativity: The Special and General Theory',
                'isbn': '9780517029619',
                'author': authors['Einstein'],
                'publisher': publishers['Princeton'],
                'category': categories['Science'],
                'edition': 'Reprint Edition',
                'language': 'English',
                'shelf_location': 5,
                'rack_location': 1,
                'copies_count': 2,
                'description': 'Einstein\'s own explanation of his theories.'
            },
            {
                'title': 'Steve Jobs',
                'isbn': '9781451648539',
                'author': authors['Isaacson'],
                'publisher': publishers['SS'],
                'category': categories['Biography'],
                'edition': 'Hardcover',
                'language': 'English',
                'shelf_location': 2,
                'rack_location': 3,
                'copies_count': 1,
                'description': 'The biography of Steve Jobs by Walter Isaacson.'
            }
        ]

        for item in books_data:
            book = Book(
                title=item['title'],
                isbn=item['isbn'],
                author_id=item['author'].id,
                publisher_id=item['publisher'].id,
                category_id=item['category'].id,
                edition=item['edition'],
                language=item['language'],
                shelf_location=item['shelf_location'],
                rack_location=item['rack_location'],
                total_copies=item['copies_count'],
                available_copies=item['copies_count'],
                description=item['description']
            )
            db.session.add(book)
            db.session.commit() # Save to generate book.id

            for i in range(1, item['copies_count'] + 1):
                # Unique copy number and barcode
                copy_number = f"{book.isbn}-{i:02d}"
                barcode_str = f"BAR-{book.isbn}-{i:02d}"
                
                # Generate media
                qr_path = generate_qr(copy_number, f"qr_{copy_number}.png", upload_dir)
                bar_path = generate_barcode(barcode_str, f"bar_{copy_number}.png", upload_dir)
                
                copy = BookCopy(
                    book_id=book.id,
                    copy_number=copy_number,
                    barcode=barcode_str,
                    qr_code_path=qr_path,
                    status='Available'
                )
                db.session.add(copy)
            
            db.session.commit()
            print(f"Book '{book.title}' seeded with {item['copies_count']} copies, barcodes, and QRs.")

        # 7. Seed Initial Audit Log
        system_log = AuditLog(
            user_id=admin_user.id,
            action='DATABASE_INITIALIZED',
            details='Database tables created and default seed data successfully inserted.',
            ip_address='127.0.0.1'
        )
        db.session.add(system_log)
        db.session.commit()
        print("Audit log seeded. Database initialization complete!")

if __name__ == "__main__":
    force = "--force" in sys.argv
    seed_database(force_reset=force)
