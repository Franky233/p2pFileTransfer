import os
import sqlite3

def get_connection():
    db_path = os.path.abspath('./serverDB.db')
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    create_tables_if_needed(cur, con)
    return con, cur

def create_tables_if_needed(cur, con):
    try:
        # Create the client table if it doesn't exist
        cur.execute('''CREATE TABLE IF NOT EXISTS client (
                        ID INTEGER PRIMARY KEY,
                        IP TEXT,
                        PORT INTEGER,
                        alive INTEGER NOT NULL);''')

        # Create the client_file table if it doesn't exist
        cur.execute('''CREATE TABLE IF NOT EXISTS client_file (
                        ID INTEGER,
                        file_name TEXT NOT NULL,
                        file_size INTEGER,
                        FOREIGN KEY (ID) REFERENCES client(ID));''')

        con.commit()
    except sqlite3.DatabaseError as e:
        print(f"Error creating tables: {e}")

def set_client_unalive(cur, con, id):
    try:
        cur.execute('''
        UPDATE client
        SET alive = 0
        WHERE id = ?
        ''', (id))
        con.commit()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error updating client_unalive: {e}")

def set_client_alive(cur, con, id):
    try:
        cur.execute('''
        UPDATE client
        SET alive = 1
        WHERE id = ?
        ''', (id))
        con.commit()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error updating client_alive: {e}")

def new_client(cur, con, id):
    try:
        cur.execute('''
        INSERT INTO client (ID, IP, port, alive)
        VALUES (?, ?, ?, ?);
        ''', (id, "127.0.0.1", 1, 1))
        con.commit()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error inserting new client: {e}")


def add_client_file(cur, con, id, file_name, file_size):
    try:
        cur.execute('''
        INSERT INTO client_file (ID, file_name, file_size)
        VALUES (?, ?, ?);
        ''', (id, file_name, file_size))
        con.commit()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error inserting new client file: {e}")

    
def remove_client_file(cur, con, id, filename):
    try:
        cur.execute('''
        DELETE FROM client
        WHERE id = ?
        AND filename = ?
        ''', (id, filename))
        con.commit()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error removing client file: {e}")
        
def get_file_location(cur, con, filename):
    try:
        res = cur.execute('''
                    SELECT IP, PORT
                    FROM client c
                    JOIN client_file cf ON c.ID = cf.ID
                    WHERE file_name = ?; 
                    ''', (filename))
        return res.fetchall()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error getting file location: {e}")
        
        
def get_all_alive_clients(cur, con):
    try:
        res = cur.execute('''
                    SELECT ID, IP, PORT
                    FROM client c
                    WHERE alive = 1; 
                    ''')
        return res.fetchall()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error getting all alive clients: {e}")
        
def get_all_dead_clients(cur, con):
    try:
        res = cur.execute('''
                    SELECT ID, IP, PORT
                    FROM client c
                    WHERE alive = 0; 
                    ''')
        return res.fetchall()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error getting all unalive clients: {e}")       

def get_all_clients(cur, con):
    try:
        res = cur.execute('''
                    SELECT ID, IP, PORT
                    FROM client c
                    ''')
        return res.fetchall()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error getting all clients: {e}")
        
        
def get_all_client_files(cur, con, id):
    try:
        res = cur.execute('''
                    SELECT file_name
                    FROM client_file cf
                    WHERE ID = ?; 
                    ''', (id))
        return res.fetchall()
    except sqlite3.DatabaseError as e:
        con.rollback()  # Rollback in case of error
        print(f"Error getting files of client: {e}")