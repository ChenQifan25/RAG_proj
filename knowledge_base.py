"""
知识库
"""
import os
import config_data as config
import hashlib
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime
def check_md5(md5_str: str):
    """检查传入的md5字符串是否已经被处理过
        return False表示文件未处理过"""
    if not os.path.exists(config.md5_path):
        open(config.md5_path, 'w', encoding='utf-8').close() # 文件不存在时，自动创建后关闭
        return False
    else:
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():
            line = line.strip() # 处理字符串前后的空格和回车
            if line == md5_str:
                return True
        return False

def save_md5(md5_str: str):
    """将传入的md5字符串，记录到文件内保存"""
    with open(config.md5_path, 'a', encoding='utf-8') as f:
        f.write(md5_str + '\n')

def get_string_md5(input_str: str, encoding='utf-8'):
    """将传入的字符串转化为md5字符串"""
    str_bytes = input_str.encode(encoding=encoding)
    md5_obj = hashlib.md5()
    md5_obj.update(str_bytes)
    md5_obj = md5_obj.hexdigest()
    return md5_obj


class KonwledgeBaseService(object):
    def __init__(self):
        os.makedirs(config.persist_directory, exist_ok=True) #如果文件夹不存在创建，存在跳过
        self.chroma = Chroma(
            collection_name=config.collection_name, #数据库表名
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"),
            persist_directory=config.persist_directory, #数据库本地存储文件夹
        ) # 向量存储的实例 Chroma向量库对象
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size, # 每个文本块的最大字符数
            chunk_overlap=config.chunk_overlap, # 块与块之间的重叠字符数
            separators=config.separators,
            length_function=len,
        ) # 文本分割器对象
    
    def upload_by_str(self, data: str, filename):
        """将传入的字符串，进行向量化，存入向量数据库中"""
        # 去重
        md5_hex = get_string_md5(data)
        if check_md5(md5_hex):
            return "[跳过]内容已经存在知识库中"
        if len(data) > config.max_split_char_number:
            # 分割
            knowledge_chunks = self.spliter.split_text(data)
        else:
            knowledge_chunks = [data]
        metadata = {
            "source": filename,
            "create_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "operator": "chen",
        }
        self.chroma.add_texts(
            texts=knowledge_chunks, 
            metadatas=[metadata for _ in knowledge_chunks],
        )

        save_md5(md5_hex)
        return "[成功]上传成功"


if __name__ == '__main__':
    service = KonwledgeBaseService()
    r = service.upload_by_str("hello", "testfile")
    print(r)
