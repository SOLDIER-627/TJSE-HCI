import streamlit as st
import requests
import os
import time
import random

# 配置后端 API 地址
BACKEND_API = "http://localhost:5001/imgUpload"

def main():
    # 页面配置
    st.set_page_config(
        page_title="图像搜索系统",
        page_icon="🔍",
        layout="wide"
    )

    # 初始化会话状态
    if 'search_history' not in st.session_state:
        st.session_state.search_history = []
    if 'search_results' not in st.session_state:
        st.session_state.search_results = None
    if 'current_query' not in st.session_state:
        st.session_state.current_query = None
    if 'favorites' not in st.session_state:
        st.session_state.favorites = []
    if 'display_count' not in st.session_state:
        st.session_state.display_count = 3

    # 侧边栏 - 收藏夹和设置
    with st.sidebar:
        st.title("🔍 导航面板")

        # 搜索历史
        if st.session_state.search_history:
            st.subheader("📜 搜索历史")
            for i, query in enumerate(st.session_state.search_history[-5:]):
                if st.button(f"{i + 1}. {query[:20]}..." if len(query) > 20 else query):
                    st.session_state.current_query = query

        st.markdown("---")

        # 可折叠的收藏夹
        with st.expander("⭐ 我的收藏夹", expanded=True):
            if st.session_state.favorites:
                for i, fav in enumerate(st.session_state.favorites):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.image(fav, use_column_width=True, caption=os.path.basename(fav))
                    with col2:
                        if st.button("❌", key=f"remove_{i}"):
                            st.session_state.favorites.pop(i)
                            st.experimental_rerun()
            else:
                st.info("收藏夹为空")

        st.markdown("---")

        # 显示设置
        st.subheader("⚙️ 显示设置")
        st.session_state.display_count = st.selectbox(
            "每行显示图片数量",
            options=[1, 2, 3, 4, 6, 9],
            index=2
        )

        st.markdown("---")
        st.subheader("ℹ️ 使用帮助")
        st.markdown("""
        1. 上传一张图片作为查询
        2. 点击"开始搜索"按钮
        3. 查看并筛选结果
        4. 可以收藏喜欢的图片
        """)

    # 主界面
    st.title("🖼️ 图像搜索引擎")
    st.markdown("---")

    # 阶段1: 查询构建 (Formulation)
    st.subheader("1️⃣ 查询构建")

    uploaded_file = st.file_uploader(
        "上传查询图片",
        type=["jpg", "jpeg", "png"],
        help="支持 JPG/PNG 格式，最大文件 size 建议小于 5MB"
    )

    if uploaded_file is not None:
        st.image(uploaded_file, caption="上传的查询图片", use_column_width=True)

    # 阶段2: 启动查询 (Initiation)
    if uploaded_file:
        st.subheader("2️⃣ 启动查询")
        if st.button("🔍 开始搜索", use_container_width=True):
            with st.spinner("正在搜索相似图片..."):
                try:
                    # 记录查询时间
                    start_time = time.time()
                    # 将上传文件转换为二进制流
                    file_bytes = uploaded_file.read()
                    # 发送 POST 请求到后端
                    response = requests.post(
                        BACKEND_API,
                        files={"file": ("upload.jpg", file_bytes, "image/jpeg")},
                        timeout=30
                    )
                    # 检查响应状态
                    response.raise_for_status()
                    result_data = response.json()
                    # 计算搜索耗时
                    search_time = time.time() - start_time
                    if not result_data:
                        st.error("未找到匹配的搜索结果")
                    else:
                        # 存储结果到会话状态
                        st.session_state.search_results = result_data
                        st.session_state.current_query = uploaded_file.name
                        st.session_state.search_history.append(uploaded_file.name)
                        # 显示成功消息
                        st.success(f"搜索完成! 耗时 {search_time:.2f}秒")
                        # 自动滚动到结果部分
                        st.experimental_rerun()
                except requests.exceptions.RequestException as e:
                    st.error(f"网络请求失败: {str(e)}")
                except Exception as e:
                    st.error(f"处理失败: {str(e)}")

    # 阶段3: 查看结果 (Review)
    if st.session_state.search_results:
        st.markdown("---")
        st.subheader("3️⃣ 查看结果")
        st.write(f"找到 {len(st.session_state.search_results)} 个匹配结果")

        # 阶段4: 改进查询 (Refinement)
        with st.expander("🔧 排序选项"):
            sort_option = st.selectbox(
                "排序方式",
                ["默认排序", "名称正序", "名称倒序", "随机排序"]
            )
        # 处理排序
        image_urls = [
            f"{BACKEND_API.rsplit('/', 1)[0]}{path}"  # 构建完整URL
            for path in st.session_state.search_results.values()
        ]
        if sort_option == "名称正序":
            image_urls.sort(key=lambda x: os.path.basename(x))
        elif sort_option == "名称倒序":
            image_urls.sort(key=lambda x: os.path.basename(x), reverse=True)
        elif sort_option == "随机排序":
            random.shuffle(image_urls)

        # 显示结果画廊
        st.subheader("🎨 搜索结果")

        # 根据设置的数量创建列
        cols = st.columns(st.session_state.display_count)
        for i, url in enumerate(image_urls):
            try:
                with cols[i % st.session_state.display_count]:
                    st.image(url, use_column_width=True)
                    st.caption(os.path.basename(url))

                    # 阶段5: 使用结果 (Use)
                    with st.expander("操作"):
                        # 下载按钮
                        response = requests.get(url)
                        if response.status_code == 200:
                            st.download_button(
                                label="⬇️ 下载",
                                data=response.content,
                                file_name=os.path.basename(url),
                                mime="image/jpeg",
                                key=f"dl_{i}",
                                use_container_width=True
                            )
                        else:
                            st.write(f"下载失败，状态码: {response.status_code}")

                        # 收藏按钮
                        if st.button("⭐ 收藏", key=f"fav_{i}", use_container_width=True):
                            if url not in st.session_state.favorites:
                                st.session_state.favorites.append(url)
                                st.success("已添加到收藏夹!")
                            else:
                                st.warning("已在收藏夹中")
            except Exception as e:
                st.error(f"加载图片失败: {str(e)}")

        # 重新搜索选项
        st.markdown("---")
        st.subheader("🔄 改进查询")
        st.write("不满意结果? 尝试:")

        if st.button("📤 上传新图片重新搜索"):
            st.session_state.search_results = None
            st.session_state.current_query = None
            # 清除上传的文件
            uploaded_file = None
            st.experimental_rerun()


if __name__ == "__main__":
    main()