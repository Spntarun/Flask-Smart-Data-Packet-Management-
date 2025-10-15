from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import mysql.connector
import os
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database connection function
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="smartdatapacket_2025"
    )
    return connection

# Home route
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

# Login routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", 
                      (username, password))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if user:
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('You were successfully logged in', 'success')
            return redirect(url_for('index'))
        else:
            error = 'Invalid credentials. Please try again.'
    
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# Node management routes
@app.route('/nodes')
def nodes():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM nodes ORDER BY node_id DESC")
    nodes = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('nodes.html', nodes=nodes)

@app.route('/nodes/add', methods=['GET', 'POST'])
def add_node():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        node_name = request.form['node_name']
        ip_address = request.form['ip_address']
        mac_address = request.form['mac_address']
        location = request.form['location']
        status = request.form['status']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO nodes (node_name, ip_address, mac_address, location, status, created_by)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (node_name, ip_address, mac_address, location, status, session['user_id']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Node added successfully!', 'success')
        return redirect(url_for('nodes'))
    
    return render_template('add_node.html')

@app.route('/nodes/edit/<int:node_id>', methods=['GET', 'POST'])
def edit_node(node_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        node_name = request.form['node_name']
        ip_address = request.form['ip_address']
        mac_address = request.form['mac_address']
        location = request.form['location']
        status = request.form['status']
        
        cursor.execute("""
            UPDATE nodes 
            SET node_name = %s, ip_address = %s, mac_address = %s, location = %s, status = %s
            WHERE node_id = %s
        """, (node_name, ip_address, mac_address, location, status, node_id))
        
        conn.commit()
        flash('Node updated successfully!', 'success')
        return redirect(url_for('nodes'))
    
    cursor.execute("SELECT * FROM nodes WHERE node_id = %s", (node_id,))
    node = cursor.fetchone()
    
    cursor.close()
    conn.close()
    
    if node is None:
        flash('Node not found!', 'danger')
        return redirect(url_for('nodes'))
    
    return render_template('edit_node.html', node=node)

@app.route('/nodes/delete/<int:node_id>', methods=['POST'])
def delete_node(node_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM nodes WHERE node_id = %s", (node_id,))
    conn.commit()
    
    cursor.close()
    conn.close()
    
    flash('Node deleted successfully!', 'success')
    return redirect(url_for('nodes'))

# Routing simulation routes
@app.route('/routing')
def routing():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM nodes WHERE status = 'active'")
    active_nodes = cursor.fetchall()
    
    cursor.execute("SELECT * FROM routes ORDER BY route_id DESC")
    routes = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('routing.html', nodes=active_nodes, routes=routes)

@app.route('/routing/simulate', methods=['POST'])
def simulate_routing():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    source_id = data.get('source_id')
    destination_id = data.get('destination_id')
    
    if not source_id or not destination_id:
        return jsonify({'error': 'Source and destination nodes are required'}), 400
    
    # In a real application, this would implement the actual routing algorithm
    # For now, we'll simulate a simple route
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all active nodes to simulate routing through them
    cursor.execute("SELECT * FROM nodes WHERE status = 'active'")
    active_nodes = cursor.fetchall()
    
    # Simple simulation - just pick some random nodes as hops
    import random
    available_hops = [node for node in active_nodes 
                     if node['node_id'] != int(source_id) and node['node_id'] != int(destination_id)]
    
    # Select 1-3 random hops if available
    hop_count = min(len(available_hops), random.randint(1, 3))
    selected_hops = random.sample(available_hops, hop_count) if available_hops else []
    
    # Create hop sequence
    hop_ids = [hop['node_id'] for hop in selected_hops]
    hop_sequence = json.dumps([int(source_id)] + hop_ids + [int(destination_id)])
    
    # Save the route
    cursor.execute("""
        INSERT INTO routes (source_node_id, destination_node_id, hop_sequence, route_status)
        VALUES (%s, %s, %s, 'active')
    """, (source_id, destination_id, hop_sequence))
    
    route_id = cursor.lastrowid
    
    # Create a packet for this route
    cursor.execute("""
        INSERT INTO packets (source_node_id, destination_node_id, packet_type, packet_size, hop_count, status)
        VALUES (%s, %s, 'data', %s, %s, 'sent')
    """, (source_id, destination_id, random.randint(64, 1024), hop_count + 1))
    
    packet_id = cursor.lastrowid
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # Return the simulated route
    return jsonify({
        'route_id': route_id,
        'packet_id': packet_id,
        'source_id': int(source_id),
        'destination_id': int(destination_id),
        'hops': hop_ids,
        'status': 'active'
    })

# Intrusion detection routes
@app.route('/intrusion')
def intrusion():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM intrusion_logs ORDER BY detected_at DESC")
    logs = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('intrusion.html', logs=logs)

@app.route('/intrusion/simulate', methods=['POST'])
def simulate_intrusion():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    intrusion_type = data.get('intrusion_type')
    source_ip = data.get('source_ip')
    target_ip = data.get('target_ip')
    severity = data.get('severity', 'medium')
    
    descriptions = {
        'dos': 'Denial of Service attack detected with unusual traffic patterns',
        'spoofing': 'IP spoofing detected with forged source address',
        'flooding': 'Network flooding attack detected with excessive packets',
        'mitm': 'Man-in-the-middle attack detected with suspicious ARP activity'
    }
    
    description = descriptions.get(intrusion_type, 'Unknown intrusion type detected')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO intrusion_logs (intrusion_type, source_ip, target_ip, description, severity)
        VALUES (%s, %s, %s, %s, %s)
    """, (intrusion_type, source_ip, target_ip, description, severity))
    
    log_id = cursor.lastrowid
    
    conn.commit()
    cursor.close()
    conn.close()
    
    return jsonify({
        'log_id': log_id,
        'intrusion_type': intrusion_type,
        'source_ip': source_ip,
        'target_ip': target_ip,
        'description': description,
        'severity': severity,
        'detected_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

# Packet monitoring routes
@app.route('/packets')
def packets():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT p.*, 
               sn.node_name as source_name, 
               dn.node_name as destination_name
        FROM packets p
        LEFT JOIN nodes sn ON p.source_node_id = sn.node_id
        LEFT JOIN nodes dn ON p.destination_node_id = dn.node_id
        ORDER BY p.created_at DESC
    """)
    packets = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('packets.html', packets=packets)

@app.route('/packet_logs/<int:packet_id>')
def packet_logs(packet_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT pl.*, n.node_name
        FROM packet_logs pl
        LEFT JOIN nodes n ON pl.node_id = n.node_id
        WHERE pl.packet_id = %s
        ORDER BY pl.timestamp
    """, (packet_id,))
    logs = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('packet_logs.html', logs=logs, packet_id=packet_id)

# User management routes (admin only)
@app.route('/users')
def users():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM users ORDER BY user_id")
    users = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('users.html', users=users)

@app.route('/users/add', methods=['GET', 'POST'])
def add_user():
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        role = request.form['role']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO users (username, password, email, role)
                VALUES (%s, %s, %s, %s)
            """, (username, password, email, role))
            
            conn.commit()
            flash('User added successfully!', 'success')
            return redirect(url_for('users'))
        except mysql.connector.Error as err:
            flash(f'Error: {err}', 'danger')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('add_user.html')

@app.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        role = request.form['role']
        
        try:
            # If password is provided, update it too
            if password:
                cursor.execute("""
                    UPDATE users 
                    SET username = %s, password = %s, email = %s, role = %s
                    WHERE user_id = %s
                """, (username, password, email, role, user_id))
            else:
                cursor.execute("""
                    UPDATE users 
                    SET username = %s, email = %s, role = %s
                    WHERE user_id = %s
                """, (username, email, role, user_id))
            
            conn.commit()
            flash('User updated successfully!', 'success')
            return redirect(url_for('users'))
        except mysql.connector.Error as err:
            flash(f'Error: {err}', 'danger')
    
    cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()
    
    cursor.close()
    conn.close()
    
    if user is None:
        flash('User not found!', 'danger')
        return redirect(url_for('users'))
    
    return render_template('edit_user.html', user=user)

@app.route('/users/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if 'user_id' not in session or session['role'] != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    # Prevent deleting yourself
    if user_id == session['user_id']:
        flash('You cannot delete your own account!', 'danger')
        return redirect(url_for('users'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
    conn.commit()
    
    cursor.close()
    conn.close()
    
    flash('User deleted successfully!', 'success')
    return redirect(url_for('users'))

if __name__ == '__main__':
    app.run(debug=True)