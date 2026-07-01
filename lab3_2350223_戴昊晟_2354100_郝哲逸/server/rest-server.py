#!flask/bin/python
from flask import Flask, jsonify, abort, request, make_response, url_for, redirect, render_template
from flask_httpauth import HTTPBasicAuth
from werkzeug.utils import secure_filename
import os
import shutil
import numpy as np
from search import recommend
import tarfile
from datetime import datetime
from scipy import ndimage
from tensorflow.python.platform import gfile

UPLOAD_FOLDER_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER_DIR, 'uploads')
ALLOWED_EXTENSIONS = set(['png', 'jpg', 'jpeg'])

app = Flask(__name__, static_url_path="/server/static")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
auth = HTTPBasicAuth()

# 加载特征向量
extracted_features = np.zeros((10000, 2048), dtype=np.float32)
current_dir = os.path.dirname(os.path.abspath(__file__))
features_path = os.path.join(current_dir, 'saved_features_recom.txt')
with open(features_path, 'r') as f:
    for i, line in enumerate(f):
        extracted_features[i, :] = line.split()
print("loaded extracted_features")


# 图像搜索接口
@app.route('/imgUpload', methods=['GET', 'POST'])
def upload_img():
    print("[后端调试] 接收到图片上传请求")  # 新增调试日志
    current_dir = os.path.dirname(os.path.abspath(__file__))
    result_dir = os.path.join(current_dir, 'static/result')

    # 创建结果目录（如果不存在）
    if not gfile.Exists(result_dir):
        os.makedirs(result_dir, exist_ok=True)

    # 清空结果目录
    for filename in os.listdir(result_dir):
        file_path = os.path.join(result_dir, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception as e:
            print(f'Failed to delete {file_path}. Reason: {e}')

    if request.method == 'POST' or request.method == 'GET':
        # 检查文件是否存在
        if 'file' not in request.files:
            print('No file part')
            return jsonify({"error": "No file part"}), 400

        file = request.files['file']
        print(f"Uploading file: {file.filename}")

        # 检查文件名
        if file.filename == '':
            print('No selected file')
            return jsonify({"error": "No selected file"}), 400

        if file:
            # 保存上传的文件
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            inputloc = os.path.join(app.config['UPLOAD_FOLDER'], filename)

            # 执行图片搜索
            recommend(inputloc, extracted_features)

            # 删除上传的临时文件
            os.remove(inputloc)

            # 构建结果列表（使用正斜杠作为路径分隔符）
            image_path = "/server/static/result"
            image_list = []

            # 确保结果目录存在并且包含文件
            if os.path.exists(result_dir) and os.listdir(result_dir):
                for file in os.listdir(result_dir):
                    if not file.startswith('.'):
                        # 使用正斜杠构建URL路径
                        image_url = f"{image_path}/{file}"
                        image_list.append(image_url)

                # 返回结果
                images = {f'image{i}': path for i, path in enumerate(image_list)}
                print(f"Returning {len(images)} results")
                return jsonify(images)
            else:
                print("Result directory is empty or does not exist")
                return jsonify({"error": "No results found"}), 404


@app.route("/")
def main():
    return render_template("main.html")


if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5001)