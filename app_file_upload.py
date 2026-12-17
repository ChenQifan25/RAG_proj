"""
基于streamlit完成web网页上传服务
pip install streamlit
streamlit web页面发生变化，代码重新执行一遍
"""

import streamlit as st
from knowledge_base import KonwledgeBaseService
import time

# 添加网页标题
st.title("知识库更新服务")

# file_uploader 文件上传
uploader_file = st.file_uploader(
    label="请上传TXT文件",
    type=["txt"],
    accept_multiple_files=False, #False表示仅接受单个文件上传
)

if "service" not in st.session_state: # st.session_state字典结构，不会随着页面刷新而reset
    st.session_state["service"] = KonwledgeBaseService()

if uploader_file is not None:
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024 # KB

    st.subheader(f"文件名: {file_name}")
    st.write(f"格式: {file_type} | 大小: {file_size:.2f} KB")

    # get_value
    text = uploader_file.getvalue().decode("utf-8")
    with st.spinner("正在上传..."): # 显示等待动画
        time.sleep(1)
        result = st.session_state["service"].upload_by_str(text, file_name)
        st.write(result)
