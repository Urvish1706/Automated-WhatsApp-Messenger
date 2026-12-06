from database import execute
from messenger import validate_phone


def add_contact(name, phone):
    if not name.strip():
        raise ValueError("Enter contact name")

    if not validate_phone(phone):
        raise ValueError("Invalid phone number")

    execute("""
        INSERT INTO contacts (name, phone)
        VALUES (?, ?)
    """, (name.strip(), phone))


def get_contacts():
    return execute("""
        SELECT id, name, phone
        FROM contacts ORDER BY name
    """)


def delete_contact(contact_id):
    execute("""
        DELETE FROM contacts WHERE id=?
    """, (contact_id,))