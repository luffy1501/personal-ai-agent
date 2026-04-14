from langchain_community.tools import DuckDuckGoSearchRun
search = DuckDuckGoSearchRun()
try:
    print(search.run("Python version"))
except Exception as e:
    print(e)
