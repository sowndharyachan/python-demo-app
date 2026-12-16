from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return """
    <html>
    <head>
        <title>Network Dashboard</title>
        <style>
            body {
                font-family: Arial;
                background: #f4f6f9;
                text-align: center;
            }
            h1 {
                background: #0078d4;
                color: white;
                padding: 20px;
            }
            .container {
                background: white;
                padding: 30px;
                margin: 40px auto;
                max-width: 700px;
                border-radius: 10px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
            }
            th, td {
                padding: 15px;
                border: 1px solid #ddd;
            }
            th {
                background: #0078d4;
                color: white;
            }
        </style>
    </head>
    <body>
        <h1>Network Monitoring Dashboard</h1>

        <div class="container">
            <h2>Network Device Status</h2>

            <table>
                <tr>
                    <th>Device</th>
                    <th>IP Address</th>
                    <th>Status</th>
                </tr>
                <tr>
                    <td>Router</td>
                    <td>192.168.1.10</td>
                    <td style="color:green">Online</td>
                </tr>
                <tr>
                    <td>Switch</td>
                    <td>192.168.1.20</td>
                    <td style="color:green">Online</td>
                </tr>
                <tr>
                    <td>Firewall</td>
                    <td>192.168.1.30</td>
                    <td style="color:red">Offline</td>
                </tr>
            </table>

            <br>
            <button onclick="location.reload()">
                Refresh Dashboard
            </button>
        </div>
    </body>
    </html>
    """

@app.route('/health')
def health():
    return {"status": "UP"}, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
