"""Phase 6 — SQLAlchemy 2.0: All concepts in ~140 lines (uses SQLite, no setup needed)
Run: pip install sqlalchemy
Then: python examples.py
"""
from sqlalchemy import create_engine, select, desc, String, Text, ForeignKey, Table, Column
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, joinedload

# 1. Engine & Base
engine = create_engine("sqlite:///demo.db", echo=False)
Session = sessionmaker(bind=engine)

class Base(DeclarativeBase): pass

# 2. Models — One-to-Many (User → Posts)
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    posts: list["Post"] = relationship(back_populates="author", cascade="all, delete-orphan")
    def __repr__(self): return f"User(id={self.id}, name='{self.name}')"

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text, default="")
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    author: "User" = relationship(back_populates="posts")
    def __repr__(self): return f"Post(id={self.id}, title='{self.title}')"

# 3. Many-to-Many (Student ↔ Course)
student_course = Table("student_course", Base.metadata,
    Column("student_id", ForeignKey("students.id"), primary_key=True),
    Column("course_id", ForeignKey("courses.id"), primary_key=True))

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    courses: list["Course"] = relationship(secondary=student_course, back_populates="students")

class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    students: list["Student"] = relationship(secondary=student_course, back_populates="courses")

# Create tables
Base.metadata.create_all(engine)
db = Session()

# 4. CRUD Operations
# CREATE
u1 = User(name="Alice", email="alice@example.com")
u2 = User(name="Bob", email="bob@example.com")
db.add_all([u1, u2]); db.commit(); db.refresh(u1); db.refresh(u2)
print(f"Created: {u1}, {u2}")

# CREATE with relationship
p1 = Post(title="Hello World", content="First post", user_id=u1.id)
p2 = Post(title="FastAPI Guide", content="Deep dive", user_id=u1.id)
p3 = Post(title="Bob's Post", content="Hi", user_id=u2.id)
db.add_all([p1, p2, p3]); db.commit()

# READ — all
users = db.execute(select(User)).scalars().all()
print(f"All users: {users}")

# READ — single
user = db.execute(select(User).where(User.id == 1)).scalar_one_or_none()
print(f"Single: {user}")

# READ — filter + like
found = db.execute(select(User).where(User.name.like("%Ali%"))).scalars().all()
print(f"Filter (like): {found}")

# READ — order by
ordered = db.execute(select(User).order_by(desc(User.id))).scalars().all()
print(f"Ordered desc: {ordered}")

# READ — pagination (LIMIT + OFFSET)
page = db.execute(select(Post).offset(0).limit(2)).scalars().all()
print(f"Page 1 (limit 2): {page}")

# UPDATE
user.name = "Alice Updated"
db.commit(); db.refresh(user)
print(f"Updated: {user}")

# 5. Relationships
print(f"\nAlice's posts: {user.posts}")       # Lazy load
print(f"Post author: {p3.author}")             # Back-reference

# 6. Eager Loading (solves N+1)
stmt = select(User).options(joinedload(User.posts))
users = db.execute(stmt).unique().scalars().all()
print(f"\nEager loaded:")
for u in users:
    print(f"  {u.name}: {[p.title for p in u.posts]}")

# 7. Many-to-Many
s1 = Student(name="Charlie")
c1, c2 = Course(title="Python"), Course(title="FastAPI")
s1.courses.extend([c1, c2])
db.add(s1); db.commit()
print(f"\nM2M — {s1.name}'s courses: {[c.title for c in s1.courses]}")
print(f"Python students: {[s.name for s in c1.students]}")

# 8. Transaction (all or nothing)
try:
    db.add(User(name="Temp", email="temp@example.com"))
    db.add(User(name="Temp2", email="temp@example.com"))  # duplicate email!
    db.commit()
except Exception as e:
    db.rollback()
    print(f"\nTransaction rollback: {type(e).__name__}")

# 9. Cascade Delete (delete user → deletes posts)
bob = db.execute(select(User).where(User.name == "Bob")).scalar_one()
print(f"\nBefore delete — Bob's posts: {bob.posts}")
db.delete(bob); db.commit()
remaining = db.execute(select(Post)).scalars().all()
print(f"After cascade delete — remaining posts: {remaining}")

# 10. Repository Pattern
class UserRepository:
    def __init__(self, db): self.db = db
    def get_by_id(self, uid): return self.db.execute(select(User).where(User.id == uid)).scalar_one_or_none()
    def get_by_email(self, email): return self.db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    def create(self, **kw):
        u = User(**kw); self.db.add(u); self.db.commit(); self.db.refresh(u); return u

repo = UserRepository(db)
print(f"\nRepo get: {repo.get_by_email('alice@example.com')}")

# Cleanup
import os
db.close()
os.remove("demo.db")
print("\n✅ All SQLAlchemy concepts covered!")
