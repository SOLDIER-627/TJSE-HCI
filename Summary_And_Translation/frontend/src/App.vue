<template>
  <div class='container'>
    <div class='left-column'>
      <div class='header'>
        <div class='text-container'>
          <h1>概要生成与翻译助手</h1>
          <p>AI智能语音处理工具</p>
          <p>上传英文会议/课堂音频（支持.mp3/.wav格式）</p>
          <p>自动生成内容大纲并翻译</p>
        </div>
        <el-icon class='icon' size='50' color='#9FD6DC' style='padding-top: 20px'>
          <DataAnalysis/>
        </el-icon>
      </div>

      <!-- 上传文件列表 -->
      <ul>
        <li v-for='(file, index) in files' :key='index'>
          <div>
            <div class='file-name'>{{ file.name }}</div>
            <div class='file-date'>{{ file.date }}</div>
          </div>
          <div>
            <el-icon size='20' @click='downloadFile' style='margin-right: 8px' title="下载概要">
              <Download class='download-icon'/>
            </el-icon>
            <el-icon size='20' @click='deleteFile(index)' title="删除文件">
              <Delete class='delete-icon'/>
            </el-icon>
          </div>
        </li>
      </ul>

      <!-- 操作按钮区 -->
      <div class='button-container'>
        <label class='upload-button' @click='clearAllFiles'>
          <el-icon class='plus-delete-icon'>
            <Delete/>
          </el-icon>
          清空全部
        </label>
        <input
          type='file'
          id='fileInput'
          style='display: none'
          @change='handleFileUpload'
          accept=".wav,.mp3,.m4a"
        />
        <label for='fileInput' class='upload-button'>
          <el-icon class='plus-delete-icon'>
            <Plus/>
          </el-icon>
          上传录音文件
        </label>
      </div>

      <!-- 新增切换按钮 -->
      <div class='toggle-buttons' v-if='files.length > 0 && !isLoading'>
        <button
          :class="['toggle-button', { 'active': activeTab === 'english' }]"
          @click="activeTab = 'english'"
        >
          英文大纲
        </button>
        <button
          :class="['toggle-button', { 'active': activeTab === 'translation' }]"
          @click="activeTab = 'translation'"
        >
          中文翻译
        </button>
      </div>
    </div>

    <!-- 右侧内容展示区 -->
    <div class='right-column'>
      <div v-if='isLoading' class='spinner-container'>
        <div class='spinner'/>
        <p>正在分析音频并生成内容...</p>
        <p class='loading-tip'>AI正在处理您的录音，请稍候</p>
      </div>

      <div v-else-if='files.length > 0' class='output-container'>
        <!-- 根据activeTab显示不同内容 -->
        <div v-if='activeTab === "english"' class='section'>
          <h2><el-icon><Document/></el-icon> 英文内容大纲</h2>
          <div v-html='renderedEnglish' class='markdown-content'/>
        </div>
        <div v-if='activeTab === "translation"' class='section'>
          <h2><el-icon><Finished/></el-icon> 中文翻译版本</h2>
          <div v-html='renderedTranslation' class='markdown-content'/>
        </div>
      </div>

      <div v-else class='initial-prompt'>
        <el-empty description="请上传会议/课堂录音">
          <p class='upload-tip'>支持格式: .mp3 .wav .m4a</p>
          <p class='upload-tip'>文件大小建议不超过50MB</p>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup lang='ts'>
import { ref } from 'vue'
import { DataAnalysis, Delete, Download, Plus, Document, Finished } from '@element-plus/icons-vue'
import { marked } from 'marked'

interface FileItem {
  name: string
  date: string
  size?: string
}

const files = ref<FileItem[]>([])
const renderedEnglish = ref('')
const renderedTranslation = ref('')
const isLoading = ref(false)
const activeTab = ref<'english' | 'translation'>('english') // 新增activeTab状态
let loadingTimeout: ReturnType<typeof setTimeout> | null = null

// 其他方法保持不变...
function handleFileUpload(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (file) {
    if (file.size > 50 * 1024 * 1024) {
      ElMessage.error('文件大小超过50MB限制')
      return
    }

    const currentDate = new Date().toLocaleString()
    files.value.push({
      name: file.name,
      date: currentDate,
      size: (file.size / (1024 * 1024)).toFixed(2) + 'MB'
    })
    triggerLoading()
    target.value = ''
  }
}

function triggerLoading() {
  if (isLoading.value && loadingTimeout) {
    clearTimeout(loadingTimeout)
  }

  isLoading.value = true
  loadingTimeout = setTimeout(() => {
    fetchAndRenderOutput()
    isLoading.value = false
    loadingTimeout = null
  }, 5000)
}

function clearAllFiles() {
  files.value = []
  renderedEnglish.value = ''
  renderedTranslation.value = ''
}

function deleteFile(index: number) {
  files.value.splice(index, 1)
  if (files.value.length === 0) {
    renderedEnglish.value = ''
    renderedTranslation.value = ''
  }
}

async function fetchAndRenderOutput() {
  try {
    const englishResponse = await fetch('/output.md')
    if (!englishResponse.ok) throw new Error('获取大纲失败')
    renderedEnglish.value = marked(await englishResponse.text())

    const translationResponse = await fetch('/translation.md')
    if (!translationResponse.ok) throw new Error('获取翻译失败')
    renderedTranslation.value = marked(await translationResponse.text())

  } catch (error) {
    renderedEnglish.value = '<p class="error-message">生成内容大纲时出错</p>'
    renderedTranslation.value = '<p class="error-message">生成中文翻译时出错</p>'
    console.error('处理失败:', error)
  }
}

async function downloadFile() {
  try {
    const response = await fetch('/translation.md')
    if (!response.ok) throw new Error('下载文件失败')

    const blob = await response.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '翻译.md'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error('下载文本概要失败')
    console.error('下载失败:', error)
  }
}
</script>

<style scoped lang='css'>
/* 基础样式 */
* {
  user-select: none;
  -webkit-user-drag: none;
}

.container {
  margin: 30px 22px;
  display: flex;
  height: calc(100vh - 64px);
  width: calc(100vw - 64px);
  border: 2px solid #86C8D6;
  border-radius: 16px;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

/* 左侧列样式 */
.left-column {
  flex: 0 0 400px;
  padding: 20px;
  width: 400px;
  background-color: #E0F2F1;
  border-right: 2px solid #9FD6DC;
  display: flex;
  flex-direction: column;
}

/* 右侧列样式 */
.right-column {
  flex-grow: 1;
  padding: 20px;
  overflow-y: auto;
  background-color: #FFFFFF;
}

/* 标题样式 */
h1 {
  color: #1A365D;
  margin-bottom: 10px;
}

.text-container p {
  margin: 5px 0;
  color: #666;
  font-size: 14px;
}

/* 文件列表样式 */
ul {
  list-style-type: none;
  padding: 0;
  flex-grow: 1;
  overflow-y: auto;
  margin: 20px 0;
}

li {
  padding: 14px;
  margin-bottom: 12px;
  background-color: white;
  border: 3px solid #5AA1AF;
  border-radius: 16px;
  color: #333333;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: all 0.3s;
}

li:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.file-name {
  font-weight: bold;
  margin-bottom: 4px;
}

.file-date {
  font-size: 12px;
  color: #6B7280;
}

/* 按钮样式 */
.button-container {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 20px;
  gap: 20px;
}

.upload-button {
  padding: 10px 20px;
  background-color: white;
  border: 2px solid #FF6B6B;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  border-radius: 16px;
  cursor: pointer;
  display: flex;
  align-items: center;
  transition: all 0.3s;
}

.upload-button:hover {
  background-color: #F6F6F6;
  transform: translateY(-2px);
}

.plus-delete-icon {
  margin-right: 8px;
}

/* 加载状态样式 */
.spinner-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.spinner {
  border: 8px solid #F3F3F3;
  border-top: 8px solid #5AA1AF;
  border-radius: 50%;
  width: 60px;
  height: 60px;
  animation: spin 2s linear infinite;
  margin-bottom: 20px;
}

.loading-tip {
  color: #888;
  font-size: 14px;
  margin-top: 10px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 输出内容样式 */
.output-container {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.section {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.section h2 {
  color: #2B6CB0;
  margin-top: 0;
  padding-bottom: 10px;
  border-bottom: 1px solid #E3F1F8;
  display: flex;
  align-items: center;
  gap: 8px;
}

.markdown-content {
  line-height: 1.6;
  padding: 10px;
}

.markdown-content :deep(h3) {
  color: #333;
  margin: 15px 0 10px 0;
}

.markdown-content :deep(ul) {
  padding-left: 20px;
}

.markdown-content :deep(li) {
  margin-bottom: 8px;
  padding: 0;
  border: none;
  box-shadow: none;
}

.error-message {
  color: #FF4D4F;
}

/* 初始状态提示 */
.initial-prompt {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.upload-tip {
  color: #888;
  font-size: 12px;
  margin-top: 5px;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
}

::-webkit-scrollbar-thumb {
  background-color: #E3F1F8;
  border-radius: 4px;
}

.toggle-buttons {
  display: flex;
  margin-top: 20px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.toggle-button {
  flex: 1;
  padding: 12px;
  border: none;
  background-color: #f0f0f0;
  color: #666;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.toggle-button:hover {
  background-color: #e0e0e0;
}

.toggle-button.active {
  background-color: #5AA1AF;
  color: white;
  font-weight: bold;
}

.toggle-button:first-child {
  border-right: 1px solid #ddd;
}
</style>