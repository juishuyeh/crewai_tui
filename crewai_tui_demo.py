#!/usr/bin/env python3
"""
CrewAI TUI Mini Demo
一個簡單的 CrewAI 終端使用者介面展示
"""

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header, Footer, Button, Static, DataTable, Input, TextArea, 
    ListView, ListItem, Label, ProgressBar, Tabs, TabPane
)
from textual.screen import Screen
from textual.message import Message
from textual.reactive import reactive
from datetime import datetime
import asyncio
from typing import Dict, List, Any

# 模擬 CrewAI 資料結構
class MockAgent:
    def __init__(self, name: str, role: str, goal: str, backstory: str):
        self.name = name
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.status = "待命"
        self.created_at = datetime.now()

class MockTask:
    def __init__(self, description: str, agent_name: str):
        self.description = description
        self.agent_name = agent_name
        self.status = "未開始"
        self.progress = 0
        self.created_at = datetime.now()

class MockCrew:
    def __init__(self):
        self.agents: List[MockAgent] = []
        self.tasks: List[MockTask] = []
        self.logs: List[str] = []
        self.is_running = False

    def add_agent(self, agent: MockAgent):
        self.agents.append(agent)
        self.log(f"新增 Agent: {agent.name} ({agent.role})")

    def add_task(self, task: MockTask):
        self.tasks.append(task)
        self.log(f"新增任務: {task.description}")

    def log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {message}")

# Agent 新增視窗
class AddAgentScreen(Screen):
    CSS = """
    AddAgentScreen {
        align: center middle;
    }
    
    #dialog {
        width: 60;
        height: 20;
        border: solid $primary;
        background: $surface;
    }
    
    #form {
        padding: 1;
        height: 100%;
    }
    
    .form-row {
        height: 3;
        margin: 0 0 1 0;
    }
    
    .form-row Label {
        width: 15;
        content-align: right middle;
    }
    
    .form-row Input {
        margin-left: 1;
    }
    
    #buttons {
        dock: bottom;
        height: 3;
        align: center middle;
    }
    """

    def compose(self) -> ComposeResult:
        with Container(id="dialog"):
            with Vertical(id="form"):
                yield Label("新增 Agent", id="title")
                
                with Horizontal(classes="form-row"):
                    yield Label("名稱:")
                    yield Input(placeholder="Agent 名稱", id="name")
                
                with Horizontal(classes="form-row"):
                    yield Label("角色:")
                    yield Input(placeholder="例如: 研究員", id="role")
                
                with Horizontal(classes="form-row"):
                    yield Label("目標:")
                    yield Input(placeholder="Agent 的主要目標", id="goal")
                
                with Horizontal(classes="form-row"):
                    yield Label("背景:")
                    yield Input(placeholder="Agent 的背景描述", id="backstory")
                
                with Horizontal(id="buttons"):
                    yield Button("確認", variant="primary", id="confirm")
                    yield Button("取消", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "confirm":
            name = self.query_one("#name", Input).value
            role = self.query_one("#role", Input).value
            goal = self.query_one("#goal", Input).value
            backstory = self.query_one("#backstory", Input).value
            
            if name and role and goal:
                agent = MockAgent(name, role, goal, backstory)
                self.post_message(AgentCreated(agent))
                self.dismiss(agent)
            else:
                self.notify("請填寫所有必填欄位", severity="error")
        else:
            self.dismiss(None)

# 自訂訊息
class AgentCreated(Message):
    def __init__(self, agent: MockAgent):
        self.agent = agent
        super().__init__()

class TaskProgress(Message):
    def __init__(self, task_id: int, progress: int):
        self.task_id = task_id
        self.progress = progress
        super().__init__()

# 主應用程式
class CrewAITUI(App):
    CSS = """
    .panel {
        border: solid $primary;
        margin: 1;
        padding: 1;
    }
    
    #status-panel {
        height: 8;
    }
    
    #agents-panel {
        height: 15;
    }
    
    #tasks-panel {
        height: 10;
    }
    
    #logs-panel {
        height: 12;
    }
    
    .status-item {
        margin: 0 1;
    }
    
    .agent-item {
        height: 3;
        margin: 0 0 1 0;
        padding: 1;
        border: solid $accent;
    }
    
    .task-item {
        height: 2;
        margin: 0 0 1 0;
    }
    
    #control-buttons {
        dock: bottom;
        height: 3;
        background: $surface;
    }
    
    DataTable {
        height: 100%;
    }
    """

    BINDINGS = [
        ("q", "quit", "退出"),
        ("a", "add_agent", "新增 Agent"),
        ("t", "add_task", "新增任務"),
        ("r", "run_crew", "執行 Crew"),
        ("c", "clear_logs", "清除日誌"),
    ]

    def __init__(self):
        super().__init__()
        self.crew = MockCrew()
        self.setup_demo_data()

    def setup_demo_data(self):
        """設置一些示例資料"""
        demo_agents = [
            MockAgent("研究員小王", "資料研究員", "收集和分析市場資料", "擁有5年市場分析經驗"),
            MockAgent("寫手小李", "內容創作者", "撰寫高品質的報告", "專業技術寫作背景"),
        ]
        
        for agent in demo_agents:
            self.crew.add_agent(agent)
        
        demo_tasks = [
            MockTask("分析最新市場趨勢", "研究員小王"),
            MockTask("撰寫市場分析報告", "寫手小李"),
        ]
        
        for task in demo_tasks:
            self.crew.add_task(task)

    def compose(self) -> ComposeResult:
        yield Header()
        
        # 狀態面板
        with Container(classes="panel", id="status-panel"):
            yield Label("📊 CrewAI 狀態總覽", classes="panel-title")
            with Horizontal():
                yield Label(f"Agents: {len(self.crew.agents)}", classes="status-item", id="agent-count")
                yield Label(f"任務: {len(self.crew.tasks)}", classes="status-item", id="task-count")
                yield Label("狀態: 待命", classes="status-item", id="crew-status")

        # Agents 面板
        with Container(classes="panel", id="agents-panel"):
            yield Label("👥 Agents 管理", classes="panel-title")
            yield DataTable(id="agents-table")

        # 任務面板
        with Container(classes="panel", id="tasks-panel"):
            yield Label("📋 任務執行", classes="panel-title")
            with ScrollableContainer():
                yield Static("", id="tasks-list")

        # 日誌面板
        with Container(classes="panel", id="logs-panel"):
            yield Label("📝 執行日誌", classes="panel-title")
            yield ScrollableContainer(Static("", id="logs-content"))

        # 控制按鈕
        with Horizontal(id="control-buttons"):
            yield Button("新增 Agent [A]", id="add-agent-btn", variant="primary")
            yield Button("新增任務 [T]", id="add-task-btn")
            yield Button("執行 Crew [R]", id="run-crew-btn", variant="success")
            yield Button("清除日誌 [C]", id="clear-logs-btn", variant="warning")
            yield Button("退出 [Q]", id="quit-btn", variant="error")

        yield Footer()

    def on_mount(self) -> None:
        self.update_agents_table()
        self.update_tasks_display()
        self.update_logs_display()
        self.update_status()

    def update_agents_table(self):
        table = self.query_one("#agents-table", DataTable)
        table.clear(columns=True)
        table.add_columns("名稱", "角色", "目標", "狀態")
        
        for agent in self.crew.agents:
            table.add_row(
                agent.name,
                agent.role,
                agent.goal[:30] + "..." if len(agent.goal) > 30 else agent.goal,
                agent.status
            )

    def update_tasks_display(self):
        tasks_content = ""
        for i, task in enumerate(self.crew.tasks):
            status_emoji = {
                "未開始": "⏳",
                "執行中": "🔄",
                "已完成": "✅",
                "失敗": "❌"
            }.get(task.status, "❓")
            
            tasks_content += f"{status_emoji} {task.description}\n"
            tasks_content += f"   👤 負責人: {task.agent_name} | 進度: {task.progress}%\n\n"
        
        self.query_one("#tasks-list", Static).update(tasks_content or "尚無任務")

    def update_logs_display(self):
        logs_content = "\n".join(self.crew.logs[-20:])  # 只顯示最近20條日誌
        self.query_one("#logs-content", Static).update(logs_content)

    def update_status(self):
        self.query_one("#agent-count", Label).update(f"Agents: {len(self.crew.agents)}")
        self.query_one("#task-count", Label).update(f"任務: {len(self.crew.tasks)}")
        status = "執行中" if self.crew.is_running else "待命"
        self.query_one("#crew-status", Label).update(f"狀態: {status}")

    def action_add_agent(self) -> None:
        self.push_screen(AddAgentScreen(), self.handle_agent_created)

    def handle_agent_created(self, agent: MockAgent) -> None:
        if agent:
            self.crew.add_agent(agent)
            self.update_agents_table()
            self.update_status()
            self.update_logs_display()
            self.notify(f"成功新增 Agent: {agent.name}")

    def action_add_task(self) -> None:
        if not self.crew.agents:
            self.notify("請先新增 Agent", severity="warning")
            return
        
        # 簡單的任務新增（實際應用中會有更完整的表單）
        agent_name = self.crew.agents[0].name
        task_desc = f"示例任務 {len(self.crew.tasks) + 1}"
        task = MockTask(task_desc, agent_name)
        self.crew.add_task(task)
        
        self.update_tasks_display()
        self.update_status()
        self.update_logs_display()
        self.notify(f"新增任務: {task_desc}")

    async def action_run_crew(self) -> None:
        if not self.crew.tasks:
            self.notify("請先新增任務", severity="warning")
            return
        
        if self.crew.is_running:
            self.notify("Crew 正在執行中", severity="info")
            return

        self.crew.is_running = True
        self.update_status()
        self.crew.log("🚀 開始執行 Crew...")

        # 模擬任務執行
        for i, task in enumerate(self.crew.tasks):
            task.status = "執行中"
            self.crew.log(f"開始執行任務: {task.description}")
            self.update_tasks_display()
            
            # 模擬進度更新
            for progress in range(0, 101, 20):
                task.progress = progress
                self.update_tasks_display()
                await asyncio.sleep(0.5)
            
            task.status = "已完成"
            task.progress = 100
            self.crew.log(f"✅ 任務完成: {task.description}")
            self.update_tasks_display()
            self.update_logs_display()

        self.crew.is_running = False
        self.crew.log("🎉 所有任務執行完成！")
        self.update_status()
        self.update_logs_display()
        self.notify("Crew 執行完成！", severity="success")

    def action_clear_logs(self) -> None:
        self.crew.logs.clear()
        self.update_logs_display()
        self.notify("日誌已清除")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_actions = {
            "add-agent-btn": self.action_add_agent,
            "add-task-btn": self.action_add_task,
            "run-crew-btn": lambda: self.run_worker(self.action_run_crew()),
            "clear-logs-btn": self.action_clear_logs,
            "quit-btn": self.action_quit,
        }
        
        if event.button.id in button_actions:
            button_actions[event.button.id]()

if __name__ == "__main__":
    app = CrewAITUI()
    app.title = "CrewAI TUI Demo"
    app.sub_title = "終端管理介面展示"
    app.run()
