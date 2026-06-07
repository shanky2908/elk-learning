from fastapi import FastAPI, HTTPException
import time
import socket
import json

app = FastAPI()

LOGSTASH_HOST = "localhost"
LOGSTASH_PORT = 5001

def send_log(data):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as socket_client:
            socket_client.connect((LOGSTASH_HOST, LOGSTASH_PORT))
            socket_client.sendall((json.dumps(data) + "\n").encode("utf-8"))
    except Exception:
        # If Logstash is unavailable, do not fail the HTTP request.
        pass


@app.middleware("http")
async def log_request(request, call_next):
    start_time = time.time()
    response = None
    status_code = None

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    except Exception as exc:
        status_code = 500
        raise
    finally:
        process_time = time.time() - start_time
        log_data = {
            "method": request.method,
            "url": str(request.url),
            "status_code": status_code,
            "process_time": process_time,
            "client_ip": request.client.host if request.client else None
        }
        send_log(log_data)

@app.get("/")
def home():
    return {"message": "Hello, World!"}

@app.get("/error")
def error():
    raise HTTPException(status_code=500, detail="Internal Server Error")