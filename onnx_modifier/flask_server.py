import argparse
import logging
import sys
import os
from flask import Flask, render_template, request
from .onnx_modifier import onnxModifier
logging.basicConfig(level=logging.INFO)

# 获取资源文件的路径（支持打包后的 exe）
def get_resource_path(relative_path):
    """获取资源文件的绝对路径，支持打包后的 exe"""
    try:
        # PyInstaller 创建的临时文件夹
        base_path = sys._MEIPASS
    except Exception:
        # 正常开发环境
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# 配置 Flask 应用
template_folder = get_resource_path("templates")
static_folder = get_resource_path("static")
app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
onnx_modifier = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/open_model', methods=['POST'])
def open_model():
    # https://blog.miguelgrinberg.com/post/handling-file-uploads-with-flask
    onnx_file = request.files['file']

    global onnx_modifier
    onnx_modifier = onnxModifier.from_name_protobuf_stream(
                                    onnx_file.filename, onnx_file.stream)

    return 'OK', 200

@app.route('/download', methods=['POST'])
def modify_and_download_model():
    modify_info = request.get_json()

    global onnx_modifier
    onnx_modifier.reload()   # allow downloading for multiple times
    onnx_modifier.modify(modify_info)
    save_path = onnx_modifier.check_and_save_model()

    return save_path

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', type=str, default='127.0.0.1',
                        help='The hostname to listen on. \
                              Set this to "0.0.0.0" to have the server available externally as well')
    parser.add_argument('--port', type=int, default=5000,
                        help='The port of the webserver. Defaults to 5000.')
    parser.add_argument('--debug', type=bool, default=False,
                        help='Enable or disable debug mode.')

    args = parser.parse_args()
    return args

def launch_flask_server():
    args = parse_args()
    app.run(host=args.host, port=args.port, debug=args.debug)

def build_desktop_app():
    '''generating excutable files.

    The following are some notes about How I worked for it.
    1. How to make flaskwebgui work as expected:
        a. install flaskwebgui: `pip install flaskwebgui`
            - flaskwebgui github repo: https://github.com/ClimenteA/flaskwebgui
        b. add some scripts to keep server running while gui is running
            - see here: https://github.com/ClimenteA/flaskwebgui#install
            - I added the code in the static/index.js (find "keep_alive_server()")
        c. Then run: `python entry.py`, the web browser will be automatically launched for onnx-modifier

    2. How to generate executable files:
        a. For Windows:
            - Run `pyinstaller -F -n onnx-modifier -i onnx_modifier/static/favicon.png --add-data "onnx_modifier/templates;templates" --add-data "onnx_modifier/static;static" entry.py`
                - see here: https://stackoverflow.com/a/48976223/10096987
            - Then we can find the the target `.exe` file in the ./dist folder.
                - The icon will not show until we change it in another directory due to Windows Explorer caching.
                    - see here: https://stackoverflow.com/a/35783199/10096987

        b. For Ubuntu (not done):
            - Run `pyinstaller -F -n onnx-modifier -i ./static/favicon.png --add-data "templates:templates" --add-data "static:static" app_desktop.py`
                - However, I get a file with size of 400+MB

    '''
    from flaskwebgui import FlaskUI
    flask_ui = FlaskUI(app, maximized=True, idle_interval=float("inf"))
    flask_ui.run()