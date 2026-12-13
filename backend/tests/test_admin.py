from app.database import get_db
from app.main import app


def test_create_admin_makes_an_admin_account():
    from app.create_admin import create_admin

    db = next(app.dependency_overrides[get_db]())

    user = create_admin(db, "Boss@example.com", "Secret123!")

    assert (user.email, user.role) == ("boss@example.com", "admin")


def test_create_admin_promotes_an_existing_user():
    from app.create_admin import create_admin

    db = next(app.dependency_overrides[get_db]())
    first = create_admin(db, "boss@example.com", "Secret123!")
    first.role = "user"
    db.commit()

    again = create_admin(db, "boss@example.com", "Secret123!")

    assert (again.id, again.role) == (first.id, "admin")
