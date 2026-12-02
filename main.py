import sys
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, event
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

# Define models with a relationship
class Author(Base):
    __tablename__ = 'authors'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    books = relationship("Book", back_populates="author")

class Book(Base):
    __tablename__ = 'books'
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author_id = Column(Integer, ForeignKey('authors.id'))
    author = relationship("Author", back_populates="books")

# Setup in-memory SQLite database
engine = create_engine('sqlite:///:memory:')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Log SQL queries to demonstrate the N+1 problem visually
query_count = 0
@event.listens_for(engine, "before_cursor_execute")
print_sql = lambda conn, cursor, statement, parameters, context, executemany: globals().update(query_count=query_count+1)

# Seed test data
a1 = Author(name='Orhan Pamuk')
a2 = Author(name='Sabahattin Ali')
a1.books = [Book(title='Benim Adim Kirmizi'), Book(title='Kar')]
a2.books = [Book(title='Kuyucakli Yusuf'), Book(title='Korkuyu Beklerken')]
session.add_all([a1, a2])
session.commit()
session.expire_all()

print("=== 1. Demonstrating N+1 Problem (Lazy Loading) ===")
query_count = 0

# Initial query fetches all authors (1 query)
authors = session.query(Author).all()

# Accessing related books triggers N queries (N+1 total)
for author in authors:
    print(f"Author: {author.name}")
    for book in author.books:
        print(f"  - Book: {book.title}")

print(f"\nTotal executed queries with Lazy Loading: {query_count} (1 for authors + N for books)\n")

print("=== 2. Solving with Eager Loading (joinedload) ===")
from sqlalchemy.orm import joinedload

query_count = 0

# Fetch authors and books in a single query using JOIN
authors_eager = session.query(Author).options(joinedload(Author.books)).all()

for author in authors_eager:
    print(f"Author: {author.name}")
    for book in author.books:
        print(f"  - Book: {book.title}")

print(f"\nTotal executed queries with Eager Loading: {query_count} (Single optimized query)")
