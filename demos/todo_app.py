from dataclasses import dataclass, field
from typing import List
from nicegui import ui


@dataclass
class TodoItem:
    name: str
    done: bool = False


@dataclass
class TodoList:
    items: List[TodoItem] = field(default_factory=list)

    def add(self, name: str) -> None:
        if name.strip():
            self.items.append(TodoItem(name=name.strip()))

    def remove(self, item: TodoItem) -> None:
        self.items.remove(item)


todos = TodoList(
    items=[
        TodoItem("NiceGUI 4.0 살펴보기", done=True),
        TodoItem("새로운 데모 작성하기"),
        TodoItem("문서 업데이트하기"),
    ]
)


@ui.refreshable
def todo_ui() -> None:
    if not todos.items:
        ui.label("할 일이 없습니다.").classes("mx-auto text-gray-400 my-4")
        return

    done_count = sum(1 for item in todos.items if item.done)
    ui.linear_progress(done_count / len(todos.items)).props("instant-feedback").classes("mb-2")
    ui.label(f"완료: {done_count} / {len(todos.items)}").classes("text-sm text-gray-600 mb-2")

    for item in todos.items:
        with ui.row().classes("items-center w-full justify-between"):
            ui.checkbox(
                item.name,
                value=item.done,
                on_change=lambda e, i=item: (setattr(i, "done", e.value), todo_ui.refresh()),
            )
            ui.button(
                icon="delete",
                on_click=lambda _, i=item: (todos.remove(i), todo_ui.refresh()),
            ).props("flat round color=negative size=sm")


@ui.page("/")
def main_page() -> None:
    with ui.card().classes("w-full max-w-md mx-auto mt-8 p-6"):
        ui.label("Todo List").classes("text-2xl font-bold mb-4")

        with ui.row().classes("w-full items-center mb-4"):
            new_item = ui.input(placeholder="새 할 일을 입력하세요").classes("flex-grow")

            def add_todo() -> None:
                todos.add(new_item.value)
                new_item.value = ""
                todo_ui.refresh()

            new_item.on("keydown.enter", add_todo)
            ui.button("추가", on_click=add_todo)

        todo_ui()


ui.run()
