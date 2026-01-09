# db/sqlite_handler.py
import sqlite3
import json
from datetime import datetime
from typing import Optional, Dict, Any

DB_FILE = "database.db"

def get_connection():
    """Get SQLite connection with row factory"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize SQLite database with all tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON")
    
    # 1. Roles Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS roles (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE,
        created_at TEXT,
        updated_at TEXT,
        created_by INTEGER,
        updated_by INTEGER,
        is_deleted INTEGER DEFAULT 0,
        deleted_at TEXT,
        deleted_by INTEGER,
        _key TEXT UNIQUE,
        last_sync TEXT,
        is_dirty INTEGER DEFAULT 0
    )
    """)
    
    # 2. Users Table (with all Django fields)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        role_id INTEGER,
        fullname TEXT,
        username TEXT,
        email TEXT UNIQUE,
        password TEXT,
        phone TEXT,
        address TEXT,
        gender TEXT,
        last_login TEXT,
        is_logged_in INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        is_staff INTEGER DEFAULT 0,
        is_superuser INTEGER DEFAULT 0,
        created_at TEXT,
        updated_at TEXT,
        created_by INTEGER,
        updated_by INTEGER,
        is_deleted INTEGER DEFAULT 0,
        deleted_at TEXT,
        deleted_by INTEGER,
        _key TEXT UNIQUE,
        last_sync TEXT,
        is_dirty INTEGER DEFAULT 0,
        FOREIGN KEY (role_id) REFERENCES roles(id)
    )
    """)
    
    # 3. User Settings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_settings (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        item_per_page INTEGER DEFAULT 50,
        theme TEXT DEFAULT 'full',
        lang TEXT DEFAULT 'en',
        created_at TEXT,
        updated_at TEXT,
        created_by INTEGER,
        updated_by INTEGER,
        is_deleted INTEGER DEFAULT 0,
        deleted_at TEXT,
        deleted_by INTEGER,
        _key TEXT UNIQUE,
        last_sync TEXT,
        is_dirty INTEGER DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # 4. User Permissions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_permissions (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        role_id INTEGER,
        companies TEXT DEFAULT '[]',
        business_types TEXT DEFAULT '{}',
        factories TEXT DEFAULT '{}',
        user_module TEXT DEFAULT '{}',
        settings_module TEXT DEFAULT '{}',
        essential_setting_module TEXT DEFAULT '{}',
        project_setting_module TEXT DEFAULT '{}',
        product_module TEXT DEFAULT '{}',
        company_module TEXT DEFAULT '{}',
        party_module TEXT DEFAULT '{}',
        booking_module TEXT DEFAULT '{}',
        loan_module TEXT DEFAULT '{}',
        pallot_module TEXT DEFAULT '{}',
        delivery_module TEXT DEFAULT '{}',
        ledger_module TEXT DEFAULT '{}',
        hr_module TEXT DEFAULT '{}',
        accounts_module TEXT DEFAULT '{}',
        inventory_module TEXT DEFAULT '{}',
        sr_module TEXT DEFAULT '{}',
        account_setting_module TEXT DEFAULT '{}',
        bank_setting_module TEXT DEFAULT '{}',
        created_at TEXT,
        updated_at TEXT,
        created_by INTEGER,
        updated_by INTEGER,
        is_deleted INTEGER DEFAULT 0,
        deleted_at TEXT,
        deleted_by INTEGER,
        _key TEXT UNIQUE,
        last_sync TEXT,
        is_dirty INTEGER DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (role_id) REFERENCES roles(id)
    )
    """)
    
    # 5. Sync Log Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sync_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_name TEXT,
        record_id INTEGER,
        operation TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
        is_synced INTEGER DEFAULT 0,
        server_response TEXT
    )
    """)
    
    # 6. App Configuration Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS app_config (
        key TEXT PRIMARY KEY,
        value TEXT,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sync_logs_is_synced ON sync_logs(is_synced)")
    
    conn.commit()
    conn.close()

def save_user_data(user_data: Dict[str, Any]) -> bool:
    """Save or update user data from Django API to SQLite"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Save role if exists
        if 'role' in user_data and user_data['role']:
            cursor.execute("""
                INSERT OR REPLACE INTO roles 
                (id, name, created_at, updated_at, created_by, updated_by, 
                 is_deleted, deleted_at, deleted_by, _key, last_sync)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_data['role'].get('id'),
                user_data['role'].get('name'),
                user_data['role'].get('created_at'),
                user_data['role'].get('updated_at'),
                user_data['role'].get('created_by'),
                user_data['role'].get('updated_by'),
                user_data['role'].get('is_deleted', 0),
                user_data['role'].get('deleted_at'),
                user_data['role'].get('deleted_by'),
                user_data['role'].get('_key'),
                datetime.now().isoformat()
            ))
        
        # Save user
        cursor.execute("""
            INSERT OR REPLACE INTO users 
            (id, role_id, fullname, username, email, password, phone, address, gender,
             last_login, is_logged_in, is_active, is_staff, is_superuser,
             created_at, updated_at, created_by, updated_by, is_deleted,
             deleted_at, deleted_by, _key, last_sync)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_data.get('id'),
            user_data.get('role_id'),
            user_data.get('fullname'),
            user_data.get('username'),
            user_data.get('email'),
            user_data.get('password'),
            user_data.get('phone'),
            user_data.get('address'),
            user_data.get('gender'),
            user_data.get('last_login'),
            user_data.get('is_logged_in', 0),
            user_data.get('is_active', 1),
            user_data.get('is_staff', 0),
            user_data.get('is_superuser', 0),
            user_data.get('created_at'),
            user_data.get('updated_at'),
            user_data.get('created_by'),
            user_data.get('updated_by'),
            user_data.get('is_deleted', 0),
            user_data.get('deleted_at'),
            user_data.get('deleted_by'),
            user_data.get('_key'),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving user data: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def save_user_permissions(permission_data: Dict[str, Any]) -> bool:
    """Save or update user permissions from Django API"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO user_permissions 
            (id, user_id, role_id, companies, business_types, factories,
             user_module, settings_module, essential_setting_module, project_setting_module,
             product_module, company_module, party_module, booking_module, loan_module,
             pallot_module, delivery_module, ledger_module, hr_module, accounts_module,
             inventory_module, sr_module, account_setting_module, bank_setting_module,
             created_at, updated_at, created_by, updated_by, is_deleted,
             deleted_at, deleted_by, _key, last_sync)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            permission_data.get('id'),
            permission_data.get('user'),
            permission_data.get('role'),
            json.dumps(permission_data.get('companies', [])),
            json.dumps(permission_data.get('business_types', {})),
            json.dumps(permission_data.get('factories', {})),
            json.dumps(permission_data.get('user_module', {})),
            json.dumps(permission_data.get('settings_module', {})),
            json.dumps(permission_data.get('essential_setting_module', {})),
            json.dumps(permission_data.get('project_setting_module', {})),
            json.dumps(permission_data.get('product_module', {})),
            json.dumps(permission_data.get('company_module', {})),
            json.dumps(permission_data.get('party_module', {})),
            json.dumps(permission_data.get('booking_module', {})),
            json.dumps(permission_data.get('loan_module', {})),
            json.dumps(permission_data.get('pallot_module', {})),
            json.dumps(permission_data.get('delivery_module', {})),
            json.dumps(permission_data.get('ledger_module', {})),
            json.dumps(permission_data.get('hr_module', {})),
            json.dumps(permission_data.get('accounts_module', {})),
            json.dumps(permission_data.get('inventory_module', {})),
            json.dumps(permission_data.get('sr_module', {})),
            json.dumps(permission_data.get('account_setting_module', {})),
            json.dumps(permission_data.get('bank_setting_module', {})),
            permission_data.get('created_at'),
            permission_data.get('updated_at'),
            permission_data.get('created_by'),
            permission_data.get('updated_by'),
            permission_data.get('is_deleted', 0),
            permission_data.get('deleted_at'),
            permission_data.get('deleted_by'),
            permission_data.get('_key'),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving permissions: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def save_user_settings(settings_data: Dict[str, Any]) -> bool:
    """Save or update user settings"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO user_settings 
            (id, user_id, item_per_page, theme, lang,
             created_at, updated_at, created_by, updated_by, is_deleted,
             deleted_at, deleted_by, _key, last_sync)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            settings_data.get('id'),
            settings_data.get('user'),
            settings_data.get('item_per_page', 50),
            settings_data.get('theme', 'full'),
            settings_data.get('lang', 'en'),
            settings_data.get('created_at'),
            settings_data.get('updated_at'),
            settings_data.get('created_by'),
            settings_data.get('updated_by'),
            settings_data.get('is_deleted', 0),
            settings_data.get('deleted_at'),
            settings_data.get('deleted_by'),
            settings_data.get('_key'),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving settings: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_user_by_email(email: str) -> Optional[Dict]:
    """Get user by email from SQLite"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT u.*, r.name as role_name, 
               p.companies, p.user_module, p.settings_module,
               s.item_per_page, s.theme, s.lang
        FROM users u
        LEFT JOIN roles r ON u.role_id = r.id
        LEFT JOIN user_permissions p ON u.id = p.user_id
        LEFT JOIN user_settings s ON u.id = s.user_id
        WHERE u.email = ? AND u.is_active = 1 AND u.is_deleted = 0
    """, (email,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        user_dict = dict(row)
        # Parse JSON fields
        if user_dict.get('companies'):
            user_dict['companies'] = json.loads(user_dict['companies'])
        if user_dict.get('user_module'):
            user_dict['user_module'] = json.loads(user_dict['user_module'])
        if user_dict.get('settings_module'):
            user_dict['settings_module'] = json.loads(user_dict['settings_module'])
        return user_dict
    return None

def verify_local_credentials(email: str, password: str) -> bool:
    """Verify credentials against local SQLite database"""
    from passlib.hash import django_pbkdf2_sha256
    
    user = get_user_by_email(email)
    if not user:
        return False
    
    # Verify password using Django's hashing algorithm
    if django_pbkdf2_sha256.verify(password, user['password']):
        return True
    return False

def update_last_sync(table_name: str, record_id: int):
    """Update last sync timestamp"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"""
            UPDATE {table_name} 
            SET last_sync = ?, is_dirty = 0 
            WHERE id = ?
        """, (datetime.now().isoformat(), record_id))
        conn.commit()
    except Exception as e:
        print(f"Error updating sync time: {e}")
    finally:
        conn.close()

def get_unsynced_changes():
    """Get all unsynced changes for sync with server"""
    conn = get_connection()
    cursor = conn.cursor()
    
    changes = []
    
    # Check all tables for dirty records
    tables = ['users', 'user_settings', 'user_permissions']
    
    for table in tables:
        cursor.execute(f"""
            SELECT * FROM {table} 
            WHERE is_dirty = 1 AND is_deleted = 0
        """)
        rows = cursor.fetchall()
        
        for row in rows:
            changes.append({
                'table': table,
                'data': dict(row)
            })
    
    conn.close()
    return changes