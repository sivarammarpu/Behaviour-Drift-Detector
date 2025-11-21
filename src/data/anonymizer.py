import hashlib
import re

class Anonymizer:
    def __init__(self, salt: str = "default_salt"):
        self.salt = salt
        # Basic regex for emails and phone numbers
        self.email_regex = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
        self.phone_regex = re.compile(r'\+?1?\d{9,15}')

    def hash_user_id(self, user_id: str) -> str:
        """Returns a consistent hash for a given user ID."""
        return hashlib.sha256((user_id + self.salt).encode()).hexdigest()

    def scrub_text(self, text: str) -> str:
        """Removes potential PII from text."""
        text = self.email_regex.sub("[EMAIL]", text)
        text = self.phone_regex.sub("[PHONE]", text)
        return text

    def anonymize_record(self, record: dict) -> dict:
        """Anonymizes a data record (User or Message)."""
        new_record = record.copy()
        if "user_id" in new_record:
            new_record["user_id"] = self.hash_user_id(new_record["user_id"])
        if "id" in new_record and "user_id" not in new_record: 
            # If it's a user record, the 'id' is the user_id
            new_record["id"] = self.hash_user_id(new_record["id"])
        if "content" in new_record:
            new_record["content"] = self.scrub_text(new_record["content"])
        return new_record
