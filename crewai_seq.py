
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
    llm='openrouter/qwen/qwen3-coder:free'
)

writer = Agent(
    role="內容撰寫者",
    goal="創作引人入勝且結構良好的內容",
    backstory="""你是一位擅長將研究成果轉化為適合不同讀者閱讀的精彩內容的內容撰寫者。""",
    allow_delegation=True,
    verbose=True,
    llm='openrouter/qwen/qwen3-coder:free'
)

editor = Agent(
    role="內容編輯",
    goal="確保內容品質與一致性",
    backstory="""你是一位經驗豐富的編輯，對細節極為敏銳，確保內容在清晰度與準確性上達到高標準。""",
    allow_delegation=True,
    verbose=True,
    llm='openrouter/qwen/qwen3-coder:free'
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

research_task = Task(
    description="研究量子運算的最新發展",
    expected_output="包含關鍵發現與來源的完整研究摘要",
    agent=researcher
)

writing_task = Task(
    description="根據研究結果撰寫一篇文章",
    expected_output="一篇約 800 字、引人入勝的量子運算主題文章",
    agent=writer,
    context=[research_task]  # 取得研究結果作為上下文
)

editing_task = Task(
    description="編輯並潤飾文章以供發表",
    expected_output="內容更清晰流暢、可供發表的最終文章",
    agent=editor,
    context=[writing_task]  # 取得文章草稿作為上下文
)

collaborative_task = Task(
    description="""為一款全新 AI 產品制定行銷策略。

    內容撰寫者：聚焦於訊息傳遞與內容策略
    研究專家：提供市場分析與競爭對手洞察

    請協作完成一份全面性的行銷策略。""",
    expected_output="具備研究佐證的完整行銷策略",
    agent=writer  # 由撰寫者主導，但可委派研究工作給研究員
)

# 建立協作團隊
crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[research_task, writing_task, editing_task,],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff()

print(result.raw)
