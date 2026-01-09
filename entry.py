import threading
import time
from onnx_modifier.flask_server import (launch_flask_server,
                                        build_desktop_app)

MODE = "LAUNCH_SERVER"
assert MODE in ["LAUNCH_SERVER", "BUILD_EXE"]

def run_with_webview():
    """使用 webview 打开 Flask 应用"""
    import webview
    
    # 在后台线程中启动 Flask 服务器
    flask_thread = threading.Thread(target=launch_flask_server, daemon=True)
    flask_thread.start()
    
    # 等待服务器启动
    time.sleep(2)
    
    # 使用 webview 打开窗口
    webview.create_window(
        title='ONNX Modifier',
        url='http://127.0.0.1:5000',
        width=1280,
        height=800,
        resizable=True,
        fullscreen=False
    )
    webview.start()

if MODE == "LAUNCH_SERVER":
    run_with_webview()
else:
    build_desktop_app()