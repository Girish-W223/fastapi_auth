from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models, database, schemas, services

app = FastAPI()
models.Base.metadata.create_all(bind=database.engine)

@app.post("/signup")
def signup(user: schemas.UserAuth, db: Session = Depends(database.get_db)):
    user_exists = db.query(models.User).filter(models.User.username == user.username).first()
    if user_exists:
        raise HTTPException(status_code=400, detail="User exists")
        
    h_password = services.hash_password(user.password)

    new_user = models.User(
        username=user.username, 
        hashed_password=h_password, 
        role=user.role
    )
    db.add(new_user)
    db.commit()
    return {"status": "created"}

@app.post("/login")
def login(user: schemas.UserAuth, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user or not services.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="bad credentials")
    
    token = services.create_access_token(data={"sub": db_user.username, "role": db_user.role})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/movies", response_model=List[schemas.MovieShow])
def get_movies(db: Session = Depends(database.get_db), current_user: dict = Depends(services.get_current_user)):
    return db.query(models.Movie).all()

@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(database.get_db), current_user: dict = Depends(services.get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    
    db_movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")
        
    db.delete(db_movie)
    db.commit()
    return {"status": "deleted"}