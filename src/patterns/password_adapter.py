from abc import ABC, abstractmethod

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


class PasswordService(ABC):

    @abstractmethod
    def hash_password(self, password):
        pass

    @abstractmethod
    def verify_password(self, stored_hash, password):
        pass


class WerkzeugPasswordAdapter(PasswordService):

    def hash_password(self, password):
        return generate_password_hash(password)

    def verify_password(self, stored_hash, password):
        return check_password_hash(
            stored_hash, password
        )
