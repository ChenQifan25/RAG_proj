from langchain_chroma import Chroma
import config_data as config
class VectorStoreService(object):
    def __init__(self, embedding):
        
        self.embedding = embedding
        self.vectorstore = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.persist_directory,
        )
    
    def get_retriever(self):
        return self.vectorstore.as_retriever(search_kwargs={"k": config.similarity_threshold})


if __name__ == "__main__":
    from langchain_community.embeddings import DashScopeEmbeddings
    retriever = VectorStoreService(DashScopeEmbeddings(model='text-embedding-v4')).get_retriever()
    res = retriever.invoke("我的身高180cm，尺码推荐")
    print(res)
