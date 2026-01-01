print("START TEST")

from database_config import get_db_connection

print("IMPORT OK")

conn = get_db_connection()

print("AFTER CONNECT")

if conn:
    print("TEST SELESAI: DATABASE TERHUBUNG")
    conn.close()
else:
    print("TEST GAGAL")
