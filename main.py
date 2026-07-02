from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import JSONResponse
import json, datetime
from schemas import Task, UpdatedTask
from config import load_data, save_data

app = FastAPI()


@app.get("/")
def header():
    return {"message": "This is a Task Manager!!"}


@app.get("/healthcheck")
def helth_check():
    return {"health": "ok"}


@app.get("/task")
def view_tasks():
    try:
        data = load_data()
        return data
    except json.JSONDecodeError:
        return "No tasks yet..."


@app.get("/task/task_no/{task_no}")
def task(
    task_no: str = Path(..., description="Please enter the task no", example="T1")
):
    try:
        data = load_data()
    except json.JSONDecodeError:
        return "No tasks yet..."
    if task_no in data:
        return data[task_no]
    raise HTTPException(status_code=404, detail="No such task found!!!")


@app.get("/task/date/{rdate}")
def task(rdate: str = Path(..., description="Please enter the date", example="19JUNE")):
    l = []
    status = True
    try:
        data = load_data()
    except json.JSONDecodeError:
        return "No tasks yet..."
    for task_no in data:
        if data[task_no]["date"] == rdate.strip().upper():
            status = False
            l.append(data[task_no])
    if status == True:
        raise HTTPException(status_code=404, detail="No such task found!!!")
    else:
        return l


@app.get("/sorted_tasks")
def sort_tasks(sort_order: str = Query("asc", description="Choose asc or desc")):
    if sort_order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Choose from valid fields")

    # Flat, single try block covers everything from loading to sorting
    try:
        data = load_data()

        # If file is empty or missing, return an empty list safely
        if not data:
            return []

        order = True if sort_order == "desc" else False

        # This is where AttributeError or ValueError will actually happen
        sorted_data = sorted(
            data.values(),
            key=lambda x: datetime.datetime.strptime(
                x.get("date", "01JAN").upper(), "%d%B"
            ),
            reverse=order,
        )
        return sorted_data

    except json.JSONDecodeError:
        # Gracefully handles a corrupted or completely blank tasks.json file
        return []

    except AttributeError:
        # Triggers if tasks.json is a List [] instead of a Dictionary {}
        raise HTTPException(
            status_code=422,
            detail="Data structure mismatch! Your JSON file is saved as a List '[]', but your code expects a Dictionary '{}' layout.",
        )

    except ValueError as e:
        # Triggers if a date text doesn't match the '19JUNE' format pattern
        raise HTTPException(
            status_code=422,
            detail=f"Data formatting error! One of your tasks has an invalid date layout. Internal system error: {str(e)}",
        )


@app.post("/create_task")
def create_task(task: Task):
    data = load_data()
    new_task = task.model_dump(exclude=["task_no"])
    for task_id in data:
        if (
            new_task["title"] == data[task_id]["title"]
            and new_task["date"] == data[task_id]["date"]
        ):
            raise HTTPException(status_code=401, detail="Task already exists...")
        if task_id == task.task_no:
            raise HTTPException(
                status_code=401,
                detail="Task number already exists view tasks then proceed",
            )
    data[task.task_no] = new_task
    save_data(data)
    return JSONResponse(
        status_code=201, content={"message": "Task created successfully!!!!"}
    )


@app.put("/task/update/{task_no}")
def update_task(task_no: str, updatedtask: UpdatedTask):
    data = load_data()
    if task_no not in data:
        raise HTTPException(status_code=404, detail="No such task found!!!")
    updatedtask = updatedtask.model_dump(exclude_unset=True, exclude_none=True)
    actiontask = data[task_no]
    for key, value in updatedtask.items():
        actiontask[key] = value
    data[task_no] = actiontask
    save_data(data)
    return JSONResponse(status_code=200, content="Task Updated!!!")


@app.delete("/task/delete/{task_no}")
def delete_task(task_no: str):
    data = load_data()
    if task_no not in data:
        raise HTTPException(status_code=404, detail="No such task found!!!")
    del data[task_no]
    save_data(data)
    return JSONResponse(status_code=200, content="Task deletion successfull!!!")
