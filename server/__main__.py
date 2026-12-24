import uvicorn

from server.app import tao_app

if __name__ == "__main__":
    print("OGK, bản DỮ LIỆU GIẢ: mở http://127.0.0.1:8000   (Ctrl+C để dừng)")
    uvicorn.run(tao_app(), host="127.0.0.1", port=8000, log_level="warning")
