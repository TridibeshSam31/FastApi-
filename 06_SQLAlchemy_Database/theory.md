# 📘 Phase 6 — SQLAlchemy 2.0 & Database (Deep Dive)

> **Duration:** Day 7–9  
> **Goal:** Master SQLAlchemy ORM — models, relationships, queries, N+1, pagination, repository pattern  
> **Why it matters:** Database design + SQLAlchemy IS actual backend engineering

---

## 1. What is SQLAlchemy?

```
FastAPI → SQLAlchemy (ORM) → PostgreSQL
Express → Prisma (ORM)     → PostgreSQL
```

ORM = Object Relational Mapper. You write Python objects, SQLAlchemy converts them to SQL.

---

## 2. DeclarativeBase & Models

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, ForeignKey, Text
from datetime import datetime

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(200))
    is_active: Mapped[bool] = mapped_column(default=True)

    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")
```

### mapped_column Options

| Option | Meaning |
|---|---|
| `primary_key=True` | PRIMARY KEY |
| `autoincrement=True` | Auto-increment (default for PK) |
| `nullable=False` | NOT NULL (default for `Mapped[str]`) |
| `unique=True` | No duplicates |
| `index=True` | Creates B-Tree index for fast lookup |
| `default=True` | Default value |
| `server_default="now()"` | Database-level default |

---

## 3. Database Connection

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://user:pass@localhost:5432/mydb"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)

# Create tables (dev only — use Alembic in production)
Base.metadata.create_all(engine)

# FastAPI dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

## 4. CRUD Operations

```python
from sqlalchemy import select

# CREATE
user = User(name="John", email="john@gmail.com", password="hash")
db.add(user)
db.commit()
db.refresh(user)    # Gets DB-generated values (id, defaults)

# READ — All
result = db.execute(select(User))
users = result.scalars().all()

# READ — Single
result = db.execute(select(User).where(User.id == 1))
user = result.scalar_one_or_none()

# UPDATE
user.name = "Alex"
db.commit()
db.refresh(user)

# DELETE
db.delete(user)
db.commit()
```

> ⚠️ **SQLAlchemy 2.0 Note:** Use `select()` pattern. Old tutorials use `db.query(User).all()` — still works but `select()` is the modern standard.

---

## 5. One-to-Many Relationship

```
User (1) ─── (Many) Post
```

```python
class Post(Base):
    __tablename__ = "posts"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    
    author = relationship("User", back_populates="posts")
```

```python
# Access
user.posts              # List of posts (lazy loaded)
post.author             # The user object
```

---

## 6. Many-to-Many Relationship

```
Student (Many) ─── (Many) Course
```

```python
from sqlalchemy import Table, Column

student_course = Table(
    "student_course", Base.metadata,
    Column("student_id", ForeignKey("students.id"), primary_key=True),
    Column("course_id", ForeignKey("courses.id"), primary_key=True),
)

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    courses = relationship("Course", secondary=student_course, back_populates="students")

class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(primary_key=True)
    students = relationship("Student", secondary=student_course, back_populates="courses")
```

---

## 7. Cascade Delete

```python
posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")
# Delete user → automatically deletes all their posts
```

---

## 8. Lazy vs Eager Loading & N+1 Problem

### The Problem (N+1 Queries)

```python
users = db.execute(select(User)).scalars().all()    # 1 query
for user in users:
    print(user.posts)    # N queries (1 per user!)
# Total: 1 + N queries = BAD
```

### The Solution (Eager Loading)

```python
from sqlalchemy.orm import joinedload

stmt = select(User).options(joinedload(User.posts))
users = db.execute(stmt).unique().scalars().all()
# Total: 1 query with JOIN = GOOD
```

> 🎯 **Interview Favorite:** "What is the N+1 problem and how do you solve it?"

---

## 9. Filtering & Ordering

```python
from sqlalchemy import desc

# Filter
stmt = select(User).where(User.email == "john@gmail.com")
stmt = select(User).where(User.is_active == True, User.name.like("%John%"))

# Order
stmt = select(User).order_by(desc(User.id))    # Newest first

# Multiple conditions
stmt = select(User).where(User.age >= 18).where(User.is_active == True)
```

---

## 10. Pagination

```python
stmt = select(User).offset(20).limit(10)    # Page 3 (10 per page)
users = db.execute(stmt).scalars().all()
# SQL: SELECT * FROM users LIMIT 10 OFFSET 20
```

**Never do `select(User)` without limit on large tables.**

---

## 11. Transactions

```python
try:
    db.add(user)
    db.add(profile)
    db.commit()          # Both succeed
except Exception:
    db.rollback()        # Both fail — all or nothing
    raise
```

---

## 12. Soft Delete

```python
class User(Base):
    __tablename__ = "users"
    # ... other fields
    deleted_at: Mapped[datetime | None] = mapped_column(default=None)

# "Delete" = set timestamp
user.deleted_at = datetime.utcnow()
db.commit()

# Queries always filter
stmt = select(User).where(User.deleted_at.is_(None))
```

**Never use `DELETE FROM` in production. Soft delete is safer and reversible.**

---

## 13. Index — Why It Matters

```python
email: Mapped[str] = mapped_column(unique=True, index=True)
```

| Without Index | With Index |
|---|---|
| Scan 1M rows | B-Tree: ~20 lookups |
| O(n) | O(log n) |
| Slow | Fast |

> 🎯 **Interview Q:** Why index email?  
> **A:** Login queries search by email. Without index, DB scans every row. With index, it uses B-Tree for O(log n) lookup.

---

## 14. Repository Pattern

```
Router → Service → Repository → Database
```

```python
class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        result = self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    def get_by_email(self, email: str) -> User | None:
        result = self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()
```

---

## 15. Alembic — Database Migrations

**Never use `Base.metadata.create_all()` in production.**

```bash
pip install alembic
alembic init alembic
alembic revision --autogenerate -m "create users table"
alembic upgrade head
alembic downgrade -1
```

Like Git for your database schema.

---

## 16. Async SQLAlchemy

```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = create_async_engine("postgresql+asyncpg://user:pass@localhost/db")
SessionLocal = async_sessionmaker(engine)

async def get_db():
    async with SessionLocal() as session:
        yield session

# Usage
result = await db.execute(select(User))
users = result.scalars().all()
```

---

## 🧠 Interview Questions — Database

| # | Question | Key Answer |
|---|---|---|
| 1 | ORM vs Raw SQL? | ORM is safer (prevents SQL injection), more maintainable |
| 2 | N+1 problem? | Lazy loading causes 1+N queries. Fix with `joinedload()` |
| 3 | Eager vs Lazy loading? | Eager = single JOIN query. Lazy = query on access |
| 4 | Why use index? | B-Tree lookup O(log n) vs full scan O(n) |
| 5 | Soft delete? | Set `deleted_at` timestamp instead of DELETE |
| 6 | Why Alembic over create_all? | Version-controlled, reversible, team-friendly migrations |
| 7 | Repository pattern? | Separates DB access from business logic |
| 8 | cascade delete-orphan? | Auto-delete children when parent is deleted |
| 9 | `scalar_one_or_none()`? | Returns one result or None (safe single fetch) |
| 10 | Transactions? | Group multiple operations — all succeed or all rollback |

---

## 🔗 What's Next?

→ [Phase 7: Authentication](../07_Authentication/theory.md)
