import requests
import os
from PIL import Image
import io

# 后端服务器的地址
flask_api = "http://localhost:5001"

# 要上传的图片文件路径，这里需要替换成你实际的图片文件路径
image_path = "test.jpg"

# 检查文件是否存在
if not os.path.exists(image_path):
    print(f"图片文件 {image_path} 不存在，请检查路径。")
else:
    try:
        # 向服务器发送 POST 请求，上传图片
        api_url = f"{flask_api}/imgUpload"
        with open(image_path, 'rb') as f:
            response = requests.post(api_url, files={'file': f})

        # 检查响应状态码
        if response.status_code == 200:
            data = response.json()
            print("成功获取到图片列表：")
            for key, img_url in data.items():
                # 构建完整的图片 URL
                full_img_url = f"{flask_api}{img_url}"
                print(f"正在尝试获取图片：{full_img_url}")
                try:
                    # 发送请求获取图片内容
                    img_response = requests.get(full_img_url)
                    if img_response.status_code == 200:
                        # 将响应内容转换为图片对象
                        img = Image.open(io.BytesIO(img_response.content))
                        print(f"成功获取图片 {key}，尺寸为 {img.size}")
                    else:
                        print(f"获取图片 {key} 失败，状态码：{img_response.status_code}")
                except Exception as e:
                    print(f"获取图片 {key} 时发生错误：{e}")
        else:
            print(f"请求失败，状态码：{response.status_code}，错误信息：{response.text}")
    except Exception as e:
        print(f"发生异常：{e}")