Step 1: Import the SQL Database

Open MySQL Workbench
Connect to your MySQL server
Go to File → Open SQL Script
Select the database_setup.sql file
Click the ⚡ Execute button (lightning icon) or press Ctrl+Shift+Enter
Verify "Database setup completed successfully!" message appears
Refresh the Schemas panel to see the library_management database

Step 2: Install Python MySQL Connector
Open your terminal/command prompt and run:
pip install mysql-connector-python

Step 3: Configure Database Credentials

Open main.py in any text editor
Find the DB_CONFIG section (lines 11-16)
Update your MySQL credentials:
DB_CONFIG = {
       'host': 'localhost',
       'user': 'root',           # Your MySQL username
       'password': 'your_password',  # Your MySQL password
       'database': 'library_management'
   }
   
Step 4: Run the Program
python main.py

Features Included
Core Operations:

✅ Add Book (with automatic availability initialization)
✅ Add Member (with contact validation)
✅ Issue Book (with availability checks)
✅ Return Book (updates availability automatically)
✅ Reserve Book (for future borrowing)
✅ Show Available Books (with stock counts)
✅ Show Member Records (borrowing history)
✅ Show Complete Reports (all transactions)

Edit/Update Features:

✅ Edit Member Details (name, contact)
✅ Edit Book Details (name, author, genre, quantity with auto-availability update)
✅ Update Transaction Details (return dates, status changes)

Technical Features:

✅ Transaction Management: All operations use commit() and rollback()
✅ Input Validation: Prevents invalid data entry
✅ Referential Integrity: Foreign keys ensure data consistency
✅ Automatic Updates: Availability table syncs with all operations
✅ Error Handling: Graceful error messages with try-except blocks
✅ Sample Data: 10 books, 5 members, 4 sample transactions pre-loaded

Database Structure
Tables:

books - Stores all book information
members - Library member details
availability - Real-time stock tracking
reports - Complete transaction history

Sample Data Included:

10 diverse books (Fiction, Fantasy, Mystery, etc.)
5 members with unique contacts
4 transactions (2 issued, 1 returned, 1 reserved)