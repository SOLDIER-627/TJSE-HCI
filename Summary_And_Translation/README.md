# 概要生成与翻译助手

## 项目简介

概要生成与翻译助手是一个基于AI的智能语音处理工具，能够自动将英文文本或课堂录音转换为文本，生成内容大纲，并提供中文翻译版本。系统采用Whisper ASR进行语音识别，AI模型进行内容摘要和翻译，前端使用Vue.js构建用户界面。

## 主要功能

- 支持上传MP3/WAV/M4A格式的音频文件
- 自动语音识别(ASR)将音频转换为文本
- 智能分段生成内容摘要
- 自动生成格式化的文本概要
- 提供英文大纲和中文翻译双版本
- 支持下载生成的文本概要

## 技术栈

### 后端
- Python 3.10
- Whisper ASR (语音识别)
- OpenAI GPT (内容摘要和翻译)
- Transformers (深度学习模型)

### 前端
- Vue.js 
- Element Plus (UI组件库)
- Marked (Markdown渲染)

## 环境配置

### 后端环境配置

1. 进入backend目录：
```bash
cd backend
```

2. 安装Python依赖：
```bash
pip install -r requirements.txt
```

3. 在`config.py`中配置您的OpenAI API密钥

### 前端环境配置

1. 进入frontend目录：
```bash
cd frontend
```

2. 安装Node.js依赖：
```bash
cnpm install
# 或使用npm
npm install
```

## 运行程序

### 启动后端服务

```bash
python main.py [--options]
```

可用选项：
- `--audio`: 音频文件路径(推荐.wav或.mp3格式)
- `--output_file`: 输出文件路径(默认为public/output.md)
- `--language`: 音频语言(默认为english)
- `--device`: ASR模型运行的设备(自动检测)
- `--batch_size`: ASR模型的批处理大小(默认为16)
- `--minutes_template`: 文本概要模板文件路径

### 启动前端开发服务器

```bash
npm run dev
```

## 使用说明

1. 通过前端界面上传英文文本/课堂录音文件
2. 系统会自动处理音频并显示加载状态
3. 处理完成后，右侧将显示生成的英文内容大纲和中文翻译
4. 可以通过下载按钮获取文本概要

## 文件结构

```
project/
├── backend/                # 后端代码
│   ├── ASR/                # 语音识别模块
│   ├── GPT/                # GPT处理模块
│   ├── main.py             # 主程序入口
│   ├── config.py           # 配置文件
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端代码
│   ├── public/             # 公共资源
│   ├── src/                # 源代码
│   └── package.json        # 前端依赖
└── README.md               # 项目说明
```

## 注意事项

1. 确保您的OpenAI API密钥有效并有足够的额度
2. 音频文件大小建议不超过50MB
3. 首次运行会自动下载Whisper模型(约3GB)
4. 处理时间取决于音频长度和硬件性能
