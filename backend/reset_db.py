from app.database import engine, Base
from sqlalchemy import text

with engine.connect() as conn:
    # Drop all tables in the public schema to start fresh
    conn.execute(text("DROP SCHEMA public CASCADE;"))
    conn.execute(text("CREATE SCHEMA public;"))
    conn.execute(text("GRANT ALL ON SCHEMA public TO postgres;"))
    conn.execute(text("GRANT ALL ON SCHEMA public TO public;"))
    conn.commit()

print("Database reset successfully.")

# Recreate tables based on our new models
Base.metadata.create_all(bind=engine)
print("New tables created.")
