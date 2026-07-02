# Only this UI code is Gemini-made.Else all is self made.


import streamlit as st
import requests
import datetime

# Point this to where your FastAPI server is running
API_URL = "http://localhost:8000"

st.set_page_config(page_title="Task Manager", page_icon="📝", layout="wide")
st.title("📝 Task Manager UI")

# --- API Health Check ---
try:
    health = requests.get(f"{API_URL}/healthcheck").json()
    st.sidebar.success("🟢 API Status: Online")
except requests.exceptions.ConnectionError:
    st.sidebar.error("🔴 API Status: Offline (Please start your FastAPI server!)")

# --- Navigation ---
menu = ["View All Tasks", "Search Tasks", "Create Task", "Update Task", "Delete Task"]
choice = st.sidebar.radio("Navigation", menu)

st.divider()

# --- 1. View & Sort Tasks ---
if choice == "View All Tasks":
    st.header("📋 All Tasks")

    sort_order = st.radio(
        "Sort Order:",
        ["Default (Unsorted)", "Ascending (by Date)", "Descending (by Date)"],
        horizontal=True,
    )

    if sort_order == "Default (Unsorted)":
        response = requests.get(f"{API_URL}/task")
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict):
                st.json(data)
            else:
                st.info(data)  # Handles the "No tasks yet..." string
        else:
            st.error("Failed to fetch tasks.")

    else:
        order_param = "asc" if "Ascending" in sort_order else "desc"
        response = requests.get(
            f"{API_URL}/sorted_tasks", params={"sort_order": order_param}
        )

        if response.status_code == 200:
            st.json(response.json())
        else:
            st.error(f"Error sorting tasks: {response.json().get('detail')}")

# --- 2. Search Tasks ---
elif choice == "Search Tasks":
    st.header("🔍 Search Tasks")
    search_type = st.selectbox("Search by:", ["Task Number", "Date"])

    if search_type == "Task Number":
        task_no = st.text_input("Enter Task Number (e.g., T1)")
        if st.button("Search by ID"):
            response = requests.get(f"{API_URL}/task/task_no/{task_no}")
            if response.status_code == 200:
                st.json(response.json())
            else:
                st.warning(response.json().get("detail", "Task not found."))

    elif search_type == "Date":
        # The backend schema stores dates as '19JUNE', so we format the search URL accordingly
        search_date = st.date_input("Select Date")
        if st.button("Search by Date"):
            # Convert YYYY-MM-DD to e.g., 19JUNE
            rdate = search_date.strftime("%d%B").upper()
            response = requests.get(f"{API_URL}/task/date/{rdate}")
            if response.status_code == 200:
                st.json(response.json())
            else:
                st.warning(
                    response.json().get("detail", "No tasks found for this date.")
                )

# --- 3. Create Task ---
elif choice == "Create Task":
    st.header("➕ Create a New Task")
    with st.form("create_form"):
        task_no = st.text_input("Task Number (e.g., T2)")
        title = st.text_input("Title (e.g., coding, buying milk)")
        date_val = st.date_input("Date")

        submit = st.form_submit_button("Create Task")
        if submit:
            if not task_no or not title:
                st.warning("Please fill out all required fields.")
            else:
                payload = {
                    "task_no": task_no,
                    "title": title,
                    "date": str(
                        date_val
                    ),  # Sends format YYYY-MM-DD to match your Pydantic schema
                }
                response = requests.post(f"{API_URL}/create_task", json=payload)
                if response.status_code == 201:
                    st.success("Task created successfully!")
                else:
                    st.error(f"Error: {response.json().get('detail')}")

# --- 4. Update Task ---
elif choice == "Update Task":
    st.header("✏️ Update an Existing Task")
    task_no = st.text_input("Task Number to Update (e.g., T1)")

    with st.form("update_form"):
        st.info("Check the box next to the field you wish to update.")

        update_title = st.checkbox("Update Title?")
        title = st.text_input("New Title", disabled=not update_title)

        update_date = st.checkbox("Update Date?")
        date_val = st.date_input("New Date", disabled=not update_date)

        submit = st.form_submit_button("Update Task")
        if submit:
            if not task_no:
                st.warning("Please enter a Task Number to update.")
            elif not update_title and not update_date:
                st.warning("Please select at least one field to update.")
            else:
                # Always provide keys for both fields to satisfy Field(...) validation
                payload = {
                    "title": title if update_title else None,
                    "date": str(date_val) if update_date else None,
                }

                response = requests.put(
                    f"{API_URL}/task/update/{task_no}", json=payload
                )
                if response.status_code == 200:
                    st.success("Task updated successfully!")
                else:
                    st.error(f"Error: {response.json().get('detail')}")

# --- 5. Delete Task ---
elif choice == "Delete Task":
    st.header("🗑️ Delete Task")
    task_no = st.text_input("Enter Task Number to Delete (e.g., T1)")

    if st.button("Delete Task", type="primary"):
        if task_no:
            response = requests.delete(f"{API_URL}/task/delete/{task_no}")
            if response.status_code == 200:
                st.success("Task deleted successfully!")
            else:
                st.error(f"Error: {response.json().get('detail')}")
        else:
            st.warning("Please enter a Task Number.")
