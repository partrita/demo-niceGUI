import asyncio
from nicegui import ui


@ui.page("/")
def progress_page() -> None:
    with ui.card().classes("w-full max-w-md mx-auto mt-8 p-6"):
        ui.label("비동기 작업 진행률 데모").classes("text-2xl font-bold mb-4")

        progress = ui.linear_progress(value=0, show_value=False).classes("w-full mb-2")
        status_label = ui.label("대기 중...").classes("text-sm text-gray-600 mb-4")

        async def start_task() -> None:
            start_btn.disable()
            for i in range(1, 101):
                progress.value = i / 100
                status_label.set_text(f"진행 중... {i}%")
                await asyncio.sleep(0.03)
            status_label.set_text("완료!")
            ui.notify("작업이 완료되었습니다.", color="positive")
            start_btn.enable()

        start_btn = ui.button("작업 시작", on_click=start_task)


ui.run()
