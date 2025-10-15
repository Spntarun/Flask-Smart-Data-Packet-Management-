import mysql.connector
from mysql.connector import Error

def create_database():
    """
    Create the database and tables for the Smart Data Packet application
    """
    try:
        # Connect to MySQL server
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute("CREATE DATABASE IF NOT EXISTS smartdatapacket_2025")
            print("Database 'smartdatapacket_2025' created or already exists")
            
            # Switch to the database
            cursor.execute("USE smartdatapacket_2025")
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    password VARCHAR(50) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    role ENUM('admin', 'user') DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("Table 'users' created or already exists")
            
            # Create nodes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS nodes (
                    node_id INT AUTO_INCREMENT PRIMARY KEY,
                    node_name VARCHAR(50) NOT NULL,
                    ip_address VARCHAR(15) NOT NULL,
                    mac_address VARCHAR(17),
                    status ENUM('active', 'inactive', 'failed') DEFAULT 'inactive',
                    location VARCHAR(100),
                    created_by INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("Table 'nodes' created or already exists")
            
            # Create packets table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS packets (
                    packet_id INT AUTO_INCREMENT PRIMARY KEY,
                    source_node_id INT,
                    destination_node_id INT,
                    packet_type ENUM('data', 'control', 'acknowledgment'),
                    packet_size INT,
                    hop_count INT DEFAULT 0,
                    status ENUM('sent', 'received', 'in_transit', 'failed'),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("Table 'packets' created or already exists")
            
            # Create routes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS routes (
                    route_id INT AUTO_INCREMENT PRIMARY KEY,
                    source_node_id INT,
                    destination_node_id INT,
                    hop_sequence TEXT,
                    route_status ENUM('active', 'inactive', 'failed'),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("Table 'routes' created or already exists")
            
            # Create intrusion_logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS intrusion_logs (
                    log_id INT AUTO_INCREMENT PRIMARY KEY,
                    intrusion_type VARCHAR(50),
                    source_ip VARCHAR(15),
                    target_ip VARCHAR(15),
                    description TEXT,
                    severity ENUM('low', 'medium', 'high', 'critical'),
                    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("Table 'intrusion_logs' created or already exists")
            
            # Create packet_logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS packet_logs (
                    log_id INT AUTO_INCREMENT PRIMARY KEY,
                    packet_id INT,
                    node_id INT,
                    action ENUM('sent', 'received', 'forwarded', 'dropped'),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    details TEXT
                )
            """)
            print("Table 'packet_logs' created or already exists")
            
            # Insert default admin user
            cursor.execute("""
                INSERT INTO users (username, password, email, role)
                SELECT 'admin', 'admin123', 'admin@example.com', 'admin'
                WHERE NOT EXISTS (SELECT 1 FROM users WHERE username = 'admin')
            """)
            connection.commit()
            print("Default admin user created if not exists")
            
    except Error as e:
        print(f"Error: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed")

if __name__ == "__main__":
    create_database()