# 图像搜索引擎系统

## 项目概述
基于深度学习的图像检索系统，使用Inception v3模型提取图像特征，通过余弦相似度实现相似图片搜索。

## 技术栈
- **前端**：Streamlit
- **后端**：Flask
- **深度学习**：TensorFlow 1.15 + Inception v3
- **核心算法**：余弦相似度计算
- **Python版本**：3.7

## 文件结构
├── server/ # 后端服务

│ ├── rest-server.py # Flask主服务

│ ├── search.py # 搜索核心逻辑

│ ├── image_vectorizer.py # 特征提取工具

│ ├── imagenet/ # 预训练模型

│ ├── database/ # 图片数据库

│ ├── static/ # 静态文件

├── front_end.py # 前端界面

├── test.py # API测试脚本

## 如何运行？
- 在Pycharm中先运行后端服务器，运行文件rest-server.py(Shift+F10)
- 在当前文件目录终端下输入streamlit run front_end.py，运行前端界面
- （在第一步操作下还可以运行test.py测试与服务器的通讯）