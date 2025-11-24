from crewai import Agent, Crew, Task, Process
from dotenv import load_dotenv

load_dotenv()

# 建立協作代理人
researcher = Agent(
    role="研究專家",
    goal="尋找任何主題的準確、最新資訊",
    backstory="""你是一位一絲不苟的研究員，擅長在各領域中尋找可靠來源並進行事實查核。""",
    allow_delegation=True,
    verbose=True,
    llm='lm_studio/qwen/qwen3-32b'
)

writer = Agent(
    role="內容撰寫者",
    goal="創作引人入勝且結構良好的內容",
    backstory="""你是一位擅長將研究成果轉化為適合不同讀者閱讀的精彩內容的內容撰寫者。""",
    allow_delegation=True,
    verbose=True,
    llm='lm_studio/qwen/qwen3-32b'
)

editor = Agent(
    role="內容編輯",
    goal="確保內容品質與一致性",
    backstory="""你是一位經驗豐富的編輯，對細節極為敏銳，確保內容在清晰度與準確性上達到高標準。""",
    allow_delegation=True,
    verbose=True,
    llm='lm_studio/qwen/qwen3-32b'
)

# 建立鼓勵協作的任務
article_task = Task(
    description="""撰寫一篇有關「人工智慧在醫療保健的未來」的 1000 字綜合性文章。

    文章應包含：
    - 目前人工智慧在醫療領域的應用
    - 新興趨勢與技術
    - 潛在挑戰與倫理考量
    - 專家對未來五年的預測

    請與團隊成員協作，以確保內容的準確性與品質。""",
    expected_output="一篇結構良好、內容翔實且引人入勝，並具備正確引用的 1000 字文章",
    agent=writer  # 由撰寫者主導，但可委派研究工作給研究員
)

# 建立協作團隊
crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[article_task],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff()

print(result.raw)
