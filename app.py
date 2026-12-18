from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>Welcome to My DevOps Project!</h1>
    <h2>Python Flask Web Application</h2>
    <p>Deployed using AWS EC2, GitHub, Jenkins, Docker, ECR and ECS.</p>
    <p>Version 2.0</p>
     """

@app.route("/health")
def health():
    return "Application is running successfully!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
