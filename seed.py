from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Thêm sinh viên
student1 = models.Student(full_name="Nguyễn Văn An", status="ACTIVE")
student2 = models.Student(full_name="Trần Thị Bình", status="INACTIVE")

# Thêm khóa học
course1 = models.Course(name="FastAPI Basic", max_students=2, status="OPEN")
course2 = models.Course(name="SQLAlchemy Advanced", max_students=1, status="CLOSED")

db.add_all([student1, student2, course1, course2])
db.commit()
db.close()
