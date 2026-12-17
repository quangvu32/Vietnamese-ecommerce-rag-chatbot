import re
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatMessagePromptTemplate
from langchain_core.runnables import RunnablePassthrough

class Str_OutputParser(StrOutputParser):
    def __init__(self) -> None:
        super().__init__()
    
    def parse(self, text: str) -> str:
        return self.extract_answer(text)
    
    def extract_answer(self, text_response: str, pattern: str = r"Answer:\s*(.*)") -> str:
        match = re.search(pattern, text_response, re.DOTALL)
        if match:
            answer_text = match.group(1).strip()
            return answer_text
        else:
            return text_response
        
class Offline_Rag:
    def __init__(self, llm) -> None:
        self.llm = llm
        rag_template = """
        You are a professional data extractor. Do the Q&A below:
        1. "category": "dien_tu" (phones, earphones,...), "thoi_trang" (clothes, ,...)
        2. "max_price": Currency must be VND.
        Return to JSON, no other text require.
        """
        self.prompt = ChatMessagePromptTemplate(rag_template)
        self.str_parser = Str_OutputParser()
        
    def get_chain(self, retriever):
        input_data = {
            "context": retriever | self.format_docs,
            "question": RunnablePassthrough()
        }
        rag_chain = (
            input_data | self.prompt | self.llm | self.str_parser
        )
        return rag_chain
    
    def format_docs(self, docs):
        return "\n\n".join(doc.page_content for doc in docs)