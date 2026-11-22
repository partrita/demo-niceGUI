import csv
import io
from nicegui import events, ui

table_data: list[dict] = []


@ui.page("/")
def dashboard_page() -> None:
    async def handle_upload(e: events.UploadEventArguments) -> None:
        try:
            content = await e.file.text()
            reader = csv.DictReader(io.StringIO(content))
            rows = list(reader)

            if not rows or not reader.fieldnames:
                ui.notify("유효하지 않거나 비어 있는 CSV 파일입니다.", color="negative")
                return

            table_data.clear()
            table_data.extend(rows)

            table.columns = [
                {"name": h, "label": h.capitalize(), "field": h, "sortable": True}
                for h in reader.fieldnames
            ]
            table.rows = table_data
            table.update()

            update_chart()
            ui.notify(f"로드 완료: {e.file.name}", color="positive")
        except Exception as ex:
            ui.notify(f"파일 처리 오류: {ex}", color="negative")

    def update_chart() -> None:
        if not table_data:
            return
        keys = list(table_data[0].keys())
        if len(keys) < 2:
            ui.notify("차트를 그리려면 최소 2개의 열이 필요합니다.", color="warning")
            return

        x_key, y_key = keys[0], keys[1]
        x_data = [row[x_key] for row in table_data]
        try:
            y_data = [float(row[y_key]) for row in table_data]
        except ValueError:
            ui.notify(f'"{y_key}" 열에는 숫자 데이터가 있어야 합니다.', color="warning")
            return

        chart.options = {
            "title": {"text": f"{y_key.capitalize()} by {x_key.capitalize()}", "left": "center"},
            "tooltip": {"trigger": "axis"},
            "xAxis": {"type": "category", "data": x_data},
            "yAxis": {"type": "value"},
            "series": [{"data": y_data, "type": "bar"}],
        }
        chart.update()

    with ui.card().classes("w-full max-w-4xl mx-auto mt-6 p-6"):
        ui.label("CSV 데이터 대시보드").classes("text-2xl font-bold mb-2")
        ui.label("CSV 파일을 업로드하면 테이블과 EChart로 시각화합니다.").classes(
            "text-sm text-gray-600 mb-4"
        )
        ui.upload(on_upload=handle_upload, auto_upload=True).classes("w-full mb-6")

        with ui.splitter(value=50).classes("w-full") as splitter:
            with splitter.before:
                ui.label("테이블").classes("font-semibold mb-2")
                table = ui.table(columns=[], rows=[]).classes("w-full")

            with splitter.after:
                ui.label("차트").classes("font-semibold mb-2")
                chart = ui.echart(
                    {
                        "title": {"text": "데이터 없음", "left": "center"},
                        "xAxis": {"type": "category", "data": []},
                        "yAxis": {"type": "value"},
                        "series": [{"type": "bar", "data": []}],
                    }
                ).classes("w-full h-72")


ui.run()
