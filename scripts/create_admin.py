#!/usr/bin/env python3
"""
Script to create initial admin user for PAM System.
Run this after first installation.
"""

import asyncio
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.core.security import hash_password
from getpass import getpass


async def create_admin_user():
    """Create admin user interactively"""

    print("=" * 60)
    print("PAM System - Create Admin User")
    print("=" * 60)
    print()

    # Get user input
    username = input("Username: ").strip()
    if not username:
        print("Error: Username cannot be empty")
        return

    email = input("Email: ").strip()
    if not email:
        print("Error: Email cannot be empty")
        return

    full_name = input("Full Name: ").strip()

    # Get password with confirmation
    while True:
        password = getpass("Password: ")
        if len(password) < 8:
            print("Error: Password must be at least 8 characters")
            continue

        password_confirm = getpass("Confirm Password: ")
        if password != password_confirm:
            print("Error: Passwords do not match")
            continue

        break

    # Create user
    print()
    print("Creating admin user...")

    async with AsyncSessionLocal() as session:
        try:
            # Check if user already exists
            from sqlalchemy import select
            result = await session.execute(
                select(User).where(User.username == username)
            )
            existing_user = result.scalar_one_or_none()

            if existing_user:
                print(f"Error: User '{username}' already exists")
                return

            # Check if email already exists
            result = await session.execute(
                select(User).where(User.email == email)
            )
            existing_email = result.scalar_one_or_none()

            if existing_email:
                print(f"Error: Email '{email}' already in use")
                return

            # Create admin user
            admin = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                full_name=full_name or username,
                is_active=True,
                is_admin=True,
                mfa_enabled=False
            )

            session.add(admin)
            await session.commit()
            await session.refresh(admin)

            print()
            print("✓ Admin user created successfully!")
            print()
            print("User Details:")
            print(f"  ID:        {admin.id}")
            print(f"  Username:  {admin.username}")
            print(f"  Email:     {admin.email}")
            print(f"  Full Name: {admin.full_name}")
            print(f"  Admin:     Yes")
            print(f"  Active:    Yes")
            print()
            print("You can now login with these credentials.")
            print()

        except Exception as e:
            print(f"Error creating admin user: {e}")
            import traceback
            traceback.print_exc()


async def list_users():
    """List all users"""
    print("Existing users:")
    print()

    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(select(User))
        users = result.scalars().all()

        if not users:
            print("  No users found")
        else:
            for user in users:
                admin_badge = " [ADMIN]" if user.is_admin else ""
                active_badge = " [ACTIVE]" if user.is_active else " [INACTIVE]"
                mfa_badge = " [MFA]" if user.mfa_enabled else ""

                print(f"  • {user.username} ({user.email}){admin_badge}{active_badge}{mfa_badge}")

        print()


def main():
    """Main entry point"""
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        asyncio.run(list_users())
    else:
        asyncio.run(create_admin_user())


if __name__ == "__main__":
    main()
