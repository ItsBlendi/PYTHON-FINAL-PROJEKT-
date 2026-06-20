from passlib.context import CryptContext
from database.models import User
import hashlib
import secrets


class AuthHandler:
    """Authentication and authorization handler"""

    def __init__(self, db_handler):
        self.db = db_handler
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash_password(self, password):
        """Hash password using bcrypt"""
        return self.pwd_context.hash(password)

    def verify_password(self, plain_password, hashed_password):
        """Verify password"""
        return self.pwd_context.verify(plain_password, hashed_password)

    def generate_token(self, user_id):
        """Generate simple token (for demo)"""
        return hashlib.sha256(f"{user_id}{secrets.token_hex(8)}".encode()).hexdigest()

    def register(self, username, email, password):
        """Register new user"""
        # Check if username or email exists
        session = self.db.Session()
        existing = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing:
            return None

        # Hash password
        password_hash = self.hash_password(password)

        # Create user
        new_user = self.db.add_user(username, email, password_hash)
        return new_user

    def login(self, username, password):
        """Login user"""
        session = self.db.Session()

        # Find user
        user = session.query(User).filter(User.username == username).first()

        if not user:
            return None

        # Verify password
        if not self.verify_password(password, user.password_hash):
            return None

        # Check if user is active
        if not user.is_active:
            return None

        return user

    def change_password(self, user_id, old_password, new_password):
        """Change password with authorization check"""
        session = self.db.Session()
        user = session.query(User).filter(User.id == user_id).first()

        if not user:
            return False

        # Verify old password
        if not self.verify_password(old_password, user.password_hash):
            return False

        # Update password
        user.password_hash = self.hash_password(new_password)
        session.commit()
        return True

    def update_role(self, user_id, new_role, admin_user_id):
        """Update user role (admin only)"""
        # Authorization check: only admins can update roles
        admin = self.db.get_user(admin_user_id)
        if not admin or admin.role != 'admin':
            return False

        session = self.db.Session()
        user = session.query(User).filter(User.id == user_id).first()

        if user:
            user.role = new_role
            session.commit()
            return True

        return False

    def deactivate_user(self, user_id, admin_user_id):
        """Deactivate user (admin only)"""
        # Authorization check
        admin = self.db.get_user(admin_user_id)
        if not admin or admin.role != 'admin':
            return False

        session = self.db.Session()
        user = session.query(User).filter(User.id == user_id).first()

        if user:
            user.is_active = False
            session.commit()
            return True

        return False