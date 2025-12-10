"""
FILE 2: main.py
Library Management System - Class 12 IP Project
Complete menu-driven program with MySQL integration
"""

import mysql.connector
from datetime import date

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change this to your MySQL username
    'password': 'aokiro',  # Change this to your MySQL password
    'database': 'library_management'
}

def get_connection():
    """Establish and return database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

def add_book():
    """Add a new book to the library"""
    print("\n--- Add New Book ---")
    name = input("Enter book name: ").strip()
    isbn = input("Enter ISBN: ").strip()
    author = input("Enter author name: ").strip()
    genre = input("Enter genre: ").strip()
    
    try:
        quantity = int(input("Enter total quantity: "))
        if quantity < 1:
            print("Quantity must be at least 1!")
            return
    except ValueError:
        print("Invalid quantity! Please enter a number.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    try:
        # Start transaction
        conn.start_transaction()
        
        # Insert book
        query = "INSERT INTO books (name, isbn, author, genre, total_quantity) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (name, isbn, author, genre, quantity))
        book_id = cursor.lastrowid
        
        # Initialize availability
        avail_query = "INSERT INTO availability (book_id, available_count, reserved_count, issued_count) VALUES (%s, %s, 0, 0)"
        cursor.execute(avail_query, (book_id, quantity))
        
        conn.commit()
        print(f"✓ Book added successfully! Book ID: {book_id}")
        
    except mysql.connector.IntegrityError:
        conn.rollback()
        print("✗ Error: ISBN already exists!")
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def add_member():
    """Add a new member to the library"""
    print("\n--- Add New Member ---")
    name = input("Enter member name: ").strip()
    contact = input("Enter contact number: ").strip()
    
    if len(contact) != 10 or not contact.isdigit():
        print("Invalid contact number! Must be 10 digits.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    try:
        query = "INSERT INTO members (name, contact) VALUES (%s, %s)"
        cursor.execute(query, (name, contact))
        conn.commit()
        print(f"✓ Member added successfully! Member ID: {cursor.lastrowid}")
        
    except mysql.connector.IntegrityError:
        print("✗ Error: Contact number already exists!")
    except mysql.connector.Error as err:
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def issue_book():
    """Issue a book to a member"""
    print("\n--- Issue Book ---")
    
    try:
        book_id = int(input("Enter Book ID: "))
        member_id = int(input("Enter Member ID: "))
    except ValueError:
        print("Invalid input! Please enter numeric IDs.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        conn.start_transaction()
        
        # Check if book exists and get details
        cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        book = cursor.fetchone()
        if not book:
            print("✗ Book not found!")
            conn.rollback()
            return
        
        # Check if member exists
        cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()
        if not member:
            print("✗ Member not found!")
            conn.rollback()
            return
        
        # Check availability
        cursor.execute("SELECT * FROM availability WHERE book_id = %s", (book_id,))
        avail = cursor.fetchone()
        
        if avail['available_count'] <= 0:
            print(f"✗ Book not available! Available: {avail['available_count']}, Issued: {avail['issued_count']}")
            conn.rollback()
            return
        
        # Issue the book
        today = date.today()
        report_query = """INSERT INTO reports (book_id, member_id, isbn, book_name, issue_date, status) 
                         VALUES (%s, %s, %s, %s, %s, 'Issued')"""
        cursor.execute(report_query, (book_id, member_id, book['isbn'], book['name'], today))
        
        # Update availability
        update_query = """UPDATE availability 
                         SET available_count = available_count - 1, 
                             issued_count = issued_count + 1 
                         WHERE book_id = %s"""
        cursor.execute(update_query, (book_id,))
        
        conn.commit()
        print(f"✓ Book '{book['name']}' issued to {member['name']} on {today}")
        
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def return_book():
    """Return a book to the library"""
    print("\n--- Return Book ---")
    
    try:
        report_id = int(input("Enter Report/Transaction ID: "))
    except ValueError:
        print("Invalid input! Please enter numeric ID.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        conn.start_transaction()
        
        # Check if report exists and book is issued
        cursor.execute("SELECT * FROM reports WHERE id = %s", (report_id,))
        report = cursor.fetchone()
        
        if not report:
            print("✗ Transaction record not found!")
            conn.rollback()
            return
        
        if report['status'] == 'Returned':
            print("✗ This book has already been returned!")
            conn.rollback()
            return
        
        if report['status'] == 'Reserved':
            print("✗ This is a reservation, not an issue record!")
            conn.rollback()
            return
        
        # Return the book
        today = date.today()
        update_report = "UPDATE reports SET return_date = %s, status = 'Returned' WHERE id = %s"
        cursor.execute(update_report, (today, report_id))
        
        # Update availability
        update_avail = """UPDATE availability 
                         SET available_count = available_count + 1, 
                             issued_count = issued_count - 1 
                         WHERE book_id = %s"""
        cursor.execute(update_avail, (report['book_id'],))
        
        conn.commit()
        print(f"✓ Book '{report['book_name']}' returned successfully on {today}")
        
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def reserve_book():
    """Reserve a book for a member"""
    print("\n--- Reserve Book ---")
    
    try:
        book_id = int(input("Enter Book ID: "))
        member_id = int(input("Enter Member ID: "))
    except ValueError:
        print("Invalid input! Please enter numeric IDs.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        conn.start_transaction()
        
        # Check if book exists
        cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        book = cursor.fetchone()
        if not book:
            print("✗ Book not found!")
            conn.rollback()
            return
        
        # Check if member exists
        cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()
        if not member:
            print("✗ Member not found!")
            conn.rollback()
            return
        
        # Check availability
        cursor.execute("SELECT * FROM availability WHERE book_id = %s", (book_id,))
        avail = cursor.fetchone()
        
        if avail['available_count'] <= 0:
            print(f"✗ No copies available to reserve!")
            conn.rollback()
            return
        
        # Reserve the book
        today = date.today()
        report_query = """INSERT INTO reports (book_id, member_id, isbn, book_name, issue_date, status) 
                         VALUES (%s, %s, %s, %s, %s, 'Reserved')"""
        cursor.execute(report_query, (book_id, member_id, book['isbn'], book['name'], today))
        
        # Update availability
        update_query = """UPDATE availability 
                         SET available_count = available_count - 1, 
                             reserved_count = reserved_count + 1 
                         WHERE book_id = %s"""
        cursor.execute(update_query, (book_id,))
        
        conn.commit()
        print(f"✓ Book '{book['name']}' reserved for {member['name']} on {today}")
        
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def show_available_books():
    """Display all available books"""
    print("\n--- Available Books ---")
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        query = """SELECT b.id, b.name, b.isbn, b.author, b.genre, 
                          a.available_count, a.issued_count, a.reserved_count
                   FROM books b
                   JOIN availability a ON b.id = a.book_id
                   ORDER BY b.name"""
        cursor.execute(query)
        books = cursor.fetchall()
        
        if not books:
            print("No books in the library!")
            return
        
        print(f"\n{'ID':<5} {'Name':<40} {'Author':<25} {'Genre':<15} {'Available':<10} {'Issued':<8} {'Reserved':<8}")
        print("-" * 120)
        
        for book in books:
            print(f"{book['id']:<5} {book['name']:<40} {book['author']:<25} {book['genre']:<15} "
                  f"{book['available_count']:<10} {book['issued_count']:<8} {book['reserved_count']:<8}")
        
        print(f"\nTotal books: {len(books)}")
        
    except mysql.connector.Error as err:
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def show_member_records():
    """Show member borrowing history"""
    print("\n--- Member Records ---")
    
    try:
        member_id = int(input("Enter Member ID: "))
    except ValueError:
        print("Invalid input! Please enter numeric ID.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Get member details
        cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()
        
        if not member:
            print("✗ Member not found!")
            return
        
        print(f"\nMember: {member['name']} | Contact: {member['contact']}")
        print("=" * 120)
        
        # Get borrowing history
        query = """SELECT id, book_name, issue_date, return_date, status 
                   FROM reports 
                   WHERE member_id = %s 
                   ORDER BY issue_date DESC"""
        cursor.execute(query, (member_id,))
        records = cursor.fetchall()
        
        if not records:
            print("No borrowing history found.")
            return
        
        print(f"\n{'ID':<5} {'Book Name':<45} {'Issue Date':<15} {'Return Date':<15} {'Status':<10}")
        print("-" * 120)
        
        for rec in records:
            return_date = rec['return_date'] if rec['return_date'] else 'N/A'
            print(f"{rec['id']:<5} {rec['book_name']:<45} {rec['issue_date']:<15} {return_date:<15} {rec['status']:<10}")
        
        print(f"\nTotal transactions: {len(records)}")
        
    except mysql.connector.Error as err:
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def show_complete_reports():
    """Display all transaction reports"""
    print("\n--- Complete Transaction Reports ---")
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        query = """SELECT r.id, r.book_name, m.name as member_name, 
                          r.issue_date, r.return_date, r.status
                   FROM reports r
                   JOIN members m ON r.member_id = m.id
                   ORDER BY r.issue_date DESC"""
        cursor.execute(query)
        reports = cursor.fetchall()
        
        if not reports:
            print("No transaction records found!")
            return
        
        print(f"\n{'ID':<5} {'Book Name':<40} {'Member':<20} {'Issue Date':<15} {'Return Date':<15} {'Status':<10}")
        print("-" * 120)
        
        for rep in reports:
            return_date = rep['return_date'] if rep['return_date'] else 'N/A'
            print(f"{rep['id']:<5} {rep['book_name']:<40} {rep['member_name']:<20} "
                  f"{rep['issue_date']:<15} {return_date:<15} {rep['status']:<10}")
        
        print(f"\nTotal transactions: {len(reports)}")
        
    except mysql.connector.Error as err:
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def edit_member():
    """Edit member details"""
    print("\n--- Edit Member Details ---")
    
    try:
        member_id = int(input("Enter Member ID to edit: "))
    except ValueError:
        print("Invalid input! Please enter numeric ID.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Check if member exists
        cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()
        
        if not member:
            print("✗ Member not found!")
            return
        
        print(f"\nCurrent Details:")
        print(f"Name: {member['name']}")
        print(f"Contact: {member['contact']}")
        
        print("\nEnter new details (press Enter to keep current value):")
        new_name = input(f"New name [{member['name']}]: ").strip()
        new_contact = input(f"New contact [{member['contact']}]: ").strip()
        
        # Use current values if no input provided
        final_name = new_name if new_name else member['name']
        final_contact = new_contact if new_contact else member['contact']
        
        # Validate contact if changed
        if final_contact != member['contact']:
            if len(final_contact) != 10 or not final_contact.isdigit():
                print("Invalid contact number! Must be 10 digits.")
                return
        
        # Update member
        update_query = "UPDATE members SET name = %s, contact = %s WHERE id = %s"
        cursor.execute(update_query, (final_name, final_contact, member_id))
        conn.commit()
        
        print("✓ Member details updated successfully!")
        
    except mysql.connector.IntegrityError:
        print("✗ Error: Contact number already exists!")
    except mysql.connector.Error as err:
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def edit_book():
    """Edit book details"""
    print("\n--- Edit Book Details ---")
    
    try:
        book_id = int(input("Enter Book ID to edit: "))
    except ValueError:
        print("Invalid input! Please enter numeric ID.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        conn.start_transaction()
        
        # Check if book exists
        cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        book = cursor.fetchone()
        
        if not book:
            print("✗ Book not found!")
            conn.rollback()
            return
        
        # Get current availability
        cursor.execute("SELECT * FROM availability WHERE book_id = %s", (book_id,))
        avail = cursor.fetchone()
        
        print(f"\nCurrent Details:")
        print(f"Name: {book['name']}")
        print(f"Author: {book['author']}")
        print(f"Genre: {book['genre']}")
        print(f"Total Quantity: {book['total_quantity']}")
        print(f"Available: {avail['available_count']}, Issued: {avail['issued_count']}, Reserved: {avail['reserved_count']}")
        
        print("\nEnter new details (press Enter to keep current value):")
        new_name = input(f"New name [{book['name']}]: ").strip()
        new_author = input(f"New author [{book['author']}]: ").strip()
        new_genre = input(f"New genre [{book['genre']}]: ").strip()
        new_quantity = input(f"New total quantity [{book['total_quantity']}]: ").strip()
        
        # Use current values if no input provided
        final_name = new_name if new_name else book['name']
        final_author = new_author if new_author else book['author']
        final_genre = new_genre if new_genre else book['genre']
        
        # Validate and process quantity
        if new_quantity:
            try:
                final_quantity = int(new_quantity)
                if final_quantity < (avail['issued_count'] + avail['reserved_count']):
                    print(f"✗ Error: New quantity ({final_quantity}) cannot be less than "
                          f"issued + reserved copies ({avail['issued_count'] + avail['reserved_count']})!")
                    conn.rollback()
                    return
            except ValueError:
                print("Invalid quantity! Please enter a number.")
                conn.rollback()
                return
        else:
            final_quantity = book['total_quantity']
        
        # Update book details
        update_book = "UPDATE books SET name = %s, author = %s, genre = %s, total_quantity = %s WHERE id = %s"
        cursor.execute(update_book, (final_name, final_author, final_genre, final_quantity, book_id))
        
        # Update availability (recalculate available_count based on new total)
        new_available = final_quantity - avail['issued_count'] - avail['reserved_count']
        update_avail = "UPDATE availability SET available_count = %s WHERE book_id = %s"
        cursor.execute(update_avail, (new_available, book_id))
        
        # Update book name in reports if changed
        if final_name != book['name']:
            update_reports = "UPDATE reports SET book_name = %s WHERE book_id = %s"
            cursor.execute(update_reports, (final_name, book_id))
        
        conn.commit()
        print("✓ Book details updated successfully!")
        
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def update_transaction():
    """Update transaction/report details"""
    print("\n--- Update Transaction Details ---")
    
    try:
        report_id = int(input("Enter Transaction/Report ID to update: "))
    except ValueError:
        print("Invalid input! Please enter numeric ID.")
        return
    
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        conn.start_transaction()
        
        # Get transaction details
        cursor.execute("SELECT * FROM reports WHERE id = %s", (report_id,))
        report = cursor.fetchone()
        
        if not report:
            print("✗ Transaction not found!")
            conn.rollback()
            return
        
        print(f"\nCurrent Transaction Details:")
        print(f"Book: {report['book_name']}")
        print(f"Issue Date: {report['issue_date']}")
        print(f"Return Date: {report['return_date'] if report['return_date'] else 'Not returned'}")
        print(f"Status: {report['status']}")
        
        print("\nWhat would you like to update?")
        print("1. Return Date (for returned books)")
        print("2. Change Status")
        print("3. Cancel")
        
        choice = input("Enter choice (1-3): ").strip()
        
        if choice == '1':
            if report['status'] != 'Returned':
                print("✗ This book hasn't been returned yet!")
                conn.rollback()
                return
            
            new_date = input("Enter new return date (YYYY-MM-DD): ").strip()
            try:
                # Validate date format
                from datetime import datetime
                datetime.strptime(new_date, '%Y-%m-%d')
                
                update_query = "UPDATE reports SET return_date = %s WHERE id = %s"
                cursor.execute(update_query, (new_date, report_id))
                conn.commit()
                print("✓ Return date updated successfully!")
                
            except ValueError:
                print("✗ Invalid date format!")
                conn.rollback()
        
        elif choice == '2':
            print("\nStatus Options:")
            print("1. Issued")
            print("2. Returned")
            print("3. Reserved")
            
            status_choice = input("Select new status (1-3): ").strip()
            status_map = {'1': 'Issued', '2': 'Returned', '3': 'Reserved'}
            
            if status_choice not in status_map:
                print("✗ Invalid choice!")
                conn.rollback()
                return
            
            new_status = status_map[status_choice]
            
            # Note: Changing status requires availability adjustments
            # This is a simplified version - in production, you'd want more validation
            update_query = "UPDATE reports SET status = %s WHERE id = %s"
            cursor.execute(update_query, (new_status, report_id))
            conn.commit()
            print(f"✓ Status updated to {new_status}!")
            print("⚠ Note: Please manually verify availability counts are correct.")
        
        else:
            print("Update cancelled.")
            conn.rollback()
        
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"✗ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def display_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("   LIBRARY MANAGEMENT SYSTEM")
    print("="*50)
    print("1.  Add Book")
    print("2.  Add Member")
    print("3.  Issue Book")
    print("4.  Return Book")
    print("5.  Reserve Book")
    print("6.  Show Available Books")
    print("7.  Show Member Records / Borrow History")
    print("8.  Show Complete Reports")
    print("9.  Edit Member Details")
    print("10. Edit Book Details")
    print("11. Update Transaction Details")
    print("12. Exit")
    print("="*50)

def main():
    """Main program loop"""
    print("\n*** LIBRARY MANAGEMENT SYSTEM ***")
    print("Class 12 IP Project\n")
    
    # Test database connection
    conn = get_connection()
    if not conn:
        print("Failed to connect to database. Please check your configuration.")
        return
    conn.close()
    print("✓ Database connected successfully!\n")
    
    while True:
        display_menu()
        choice = input("\nEnter your choice (1-12): ").strip()
        
        if choice == '1':
            add_book()
        elif choice == '2':
            add_member()
        elif choice == '3':
            issue_book()
        elif choice == '4':
            return_book()
        elif choice == '5':
            reserve_book()
        elif choice == '6':
            show_available_books()
        elif choice == '7':
            show_member_records()
        elif choice == '8':
            show_complete_reports()
        elif choice == '9':
            edit_member()
        elif choice == '10':
            edit_book()
        elif choice == '11':
            update_transaction()
        elif choice == '12':
            print("\nThank you for using Library Management System!")
            print("Goodbye! 📚")
            break
        else:
            print("Invalid choice! Please enter a number between 1 and 12.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()