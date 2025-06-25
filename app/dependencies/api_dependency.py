# from fastapi import Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from app.database import get_db  # Adjust import as needed
# from app.auth import get_current_user  # Adjust import as needed

# def get_db_and_user():
#     db = next(get_db())
#     try:
#         user = get_current_user(db)
#         if not user:
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail="Invalid authentication credentials",
#             )
#         yield db, user
#     finally:
#         db.close()


