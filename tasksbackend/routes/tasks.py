#get all tasks
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import Task,User
from schema import taskview,taskupdate
from database import get_db
from protection import protected_route
from typing import Optional

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("/all_tasks")
def get_tasks(db:Session = Depends(get_db),current_user:User = Depends(protected_route)):
   tasks=db.query(Task).filter(Task.user_id == current_user.id).all()
   return tasks

#get chosen  tasks
@router.get("/metask")
def count_tasks(user:User = Depends(protected_route),db:Session = Depends(get_db), skip: Optional[int] = 0, limit: Optional[int] = 0):
    tasks = db.query(Task).filter(Task.user_id == user.id).offset(skip).limit(limit).all()
    if limit is None:
        return {"count": len(tasks[skip:])}
    return {"count": len(tasks[skip:skip + limit])}

#filter tasks by status
@router.get("/filter")
def filter_task(user:User = Depends(protected_route),status:Optional[str]=None,db:Session = Depends(get_db)):
      filtered_tasks=db.query(Task).filter(Task.status == status,Task.user_id == user.id).all()
    
      if not filtered_tasks:
        return {"message": "No tasks found with the specified filters"}
      return filtered_tasks
   
   
@router.get("/sort")
def sort_tasks(user:User = Depends(protected_route),db:Session = Depends(get_db),sort_by:Optional[str]=None):
   tasks=db.query(Task).filter(Task.user_id == user.id).all()
   if sort_by=="due_date":
      sorted_tasks=sorted(tasks, key=lambda x: x.due_date)
     
   
   elif sort_by=="status":
      status_order={"pending":1,"in_progress":2,"completed":3}
      sorted_tasks=sorted(tasks, key=lambda x: status_order.get(x.status, 0))
      

   else:
      return {"message":"Invalid sort_by value. Use 'due_date' or 'status'."}
   return sorted_tasks

#@app.get("/tasks/summary")
#def get_tasks_summary():
 #   total_tasks = len(tasks)
  #  completed_tasks = len([task for task in tasks if task["status"] == "completed"])
   # pending_tasks = len([task for task in tasks if task["status"] == "pending"])
    #in_progress_tasks = len([task for task in tasks if task["status"] == "inprogress"])
    
    #return {
     #   "total_tasks": total_tasks,
      #  "completed_tasks": completed_tasks,
       # "pending_tasks": pending_tasks,
        #"in_progress_tasks": in_progress_tasks
    #}

@router.get("/summary")
def get_tasks_summary(user:User = Depends(protected_route),db:Session = Depends(get_db)):
    tasks = db.query(Task).filter(Task.user_id == user.id).all()
    summary = {
        "total_tasks": len(tasks),
        "completed_tasks": 0,
        "pending_tasks": 0,
        "in_progress_tasks": 0
    }

    for task in tasks:
        status = task.status.lower()
        if status == "completed":
            summary["completed_tasks"] += 1
        elif status == "pending":
            summary["pending_tasks"] += 1
        elif status == "in_progress":
            summary["in_progress_tasks"] += 1

    return summary


#get one task
@router.get("/atask/{task_id}")
def get_task(task_id:int,user:User = Depends(protected_route),db:Session = Depends(get_db)):
   task=db.query(Task).filter(Task.id==task_id,Task.user_id==user.id).first()
   if not task:
       raise HTTPException(status_code=404,detail="Task not found")
   return task

#add tasks
@router.post("/add_tasks")
def add_task(new_task:taskview,user:User = Depends(protected_route),db:Session = Depends(get_db)):
  #new_task.user_id = user.id
  db_newtask =Task(title=new_task.title,status=new_task.status,due_date=new_task.due_date,user_id=user.id)
  db.add(db_newtask)
  db.commit()
  db.refresh(db_newtask)
  return{"message":"Task added","TASK":db_newtask}


   

#mark task as completed

@router.post("/{task_id}/completed")
def mark_task_completed(task_id:int,user:User = Depends(protected_route),db:Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    #task.update({"status": "completed"})
    task.status = "completed"
    db.commit()
    db.refresh(task)
    return {"message":"Task marked as completed","TASK":task}



   

#update one task
@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task_data: taskupdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(protected_route)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    for key, value in task_data.model_dump(exclude_unset=True).items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


#delete
@router.delete("/delete_task/{task_id}")
def delete_task(task_id:int,user:User = Depends(protected_route),db:Session = Depends(get_db)):
   task = db.query(Task).filter(Task.id == task_id, Task.user_id == user.id).first()
   if not task:
        raise HTTPException(status_code=404,detail="Task not found")
   db.delete(task)
   db.commit()
   return {"message":"Task deleted"}  


