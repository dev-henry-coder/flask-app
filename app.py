# Imports
from flask import Flask, render_template, redirect, request
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

# ----------------------------
# Initialize Flask app
# ----------------------------
app = Flask(__name__)
Scss(app)  # Optional: allows SCSS styling

# ----------------------------
# Configure database
# ----------------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config["SQLALCHEMY_TRACK_MODIFICATION"] = False
db = SQLAlchemy(app)

# ----------------------------
# Database model for tasks
# ----------------------------
class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)            # Unique ID for each task
    content = db.Column(db.String(100), nullable=False)     # Task content
    complete = db.Column(db.Integer, default=0)             # Optional: track completion
    created = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )                                                      # Timestamp when task was added

    def __repr__(self):
        return f"Task {self.id}: {self.content}"
    # Create database tables if they don't exist
with app.app_context():
    db.create_all()
# ----------------------------
# Home route: Add task and see tasks
# ----------------------------
@app.route("/", methods=["POST", "GET"])
def index():
    if request.method == "POST":
        # ----------------------------
        # Add a new task
        # ----------------------------
        current_task = request.form['content']      # Get input from form
        new_task = MyTask(content=current_task)    # type: ignore # Create new task
        try:
            db.session.add(new_task)               # Add to database session
            db.session.commit()                     # Commit changes
            return redirect("/")                    # Reload page to show tasks
        except Exception as e:
            return f"Error adding task: {e}"

    # ----------------------------
    # Display all tasks
    # ----------------------------
    tasks = MyTask.query.order_by(MyTask.created).all()  # Get all tasks
    return render_template("index.html", tasks=tasks)

# ----------------------------
# Delete route: Delete a task by ID
# ----------------------------
@app.route("/delete/<int:id>")
def delete(id:int):
    task_to_delete = MyTask.query.get_or_404(id)   # Get task or 404 if not found
    try:
        db.session.delete(task_to_delete)         # Delete from database
        db.session.commit()                        # Commit changes
        return redirect("/")                       # Go back to home
    except Exception as e:
        return f"Error deleting task: {e}"

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id:int):
    task = MyTask.query.get_or_404(id)
    if request.method == "POST":
        task.content = request.form['content']
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"Error:{e}"
    else:
        return render_template('edit.html', task=task)
# ----------------------------
# Run the app
# ----------------------------
if __name__ == "__main__":
    # Start Flask server
    app.run(debug=True)
