from crewai import Agent, Crew, Task, Process
from dotenv import load_dotenv

load_dotenv()

# 經理代理人協調團隊
manager = Agent(
    role="專案經理",
    goal="協調團隊合作並確保專案成功",
    backstory="經驗豐富的專案經理，擅長分工與品質控管",
    allow_delegation=True,
    verbose=True,
    llm='lm_studio/qwen/qwen3-coder-30b'
)

# 專家代理人
researcher = Agent(
    role="研究員",
    goal="提供準確的研究與分析",
    backstory="具備深厚分析能力的專業研究員",
    allow_delegation=False,  # 專家專注於自身專業
    verbose=True,
    llm='lm_studio/qwen/qwen3-coder-30b'
)

writer = Agent(
    role="撰稿人", 
    goal="創作引人入勝的內容",
    backstory="擅長撰寫吸引人內容的作家",
    allow_delegation=False,
    verbose=True,
    llm='lm_studio/qwen/qwen3-coder-30b'
)

# 經理主導的任務
project_task = Task(
    description="製作一份完整的市場分析報告並提出建議",
    expected_output="執行摘要、詳細分析與策略建議",
    agent=manager  # 經理會分派給專家
)

# 階層式團隊
crew = Crew(
    agents=[manager, researcher, writer],
    tasks=[project_task],
    process=Process.hierarchical,  # 經理協調所有事務
    manager_llm="lm_studio/qwen/qwen3-coder-30b",  # 指定經理用的LLM
    verbose=True
)

result = crew.kickoff()
print(result.raw)