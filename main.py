import flet as ft 
from database import main_db


def main(page: ft.Page):
    page.title = 'ToDo List'
    page.theme_mode = ft.ThemeMode.LIGHT

    task_list = ft.Column(spacing=15)

    filter_type = "all"

    def load_task():
        task_list.controls.clear()
        for task_id, task_text, completed, created_at in main_db.get_tasks(filter_type):
            task_list.controls.append(create_task_row(task_id, task_text, completed, created_at))
        page.update()

    def create_task_row(task_id, task_text, completed, created_at):
        task_field = ft.TextField(value=task_text, read_only=True, expand=True)

        task_checkbox = ft.Checkbox(
            value=bool(completed),
            on_change=lambda e: toggle_task(task_id, e.control.value)
        )

        def enable_edit():
            task_field.read_only = False 
            task_field.update()
        
        def save_task():
            main_db.update_task(task_id, new_task=task_field.value)
            task_field.read_only = True
            task_field.update()
            page.update()

        created_label = ft.Text(f"Создано: {created_at}", size=12, italic=True, color=ft.Colors.GREY)

        edit_button = ft.IconButton(icon=ft.Icons.EDIT, on_click=lambda _: enable_edit(), icon_color=ft.Colors.GREEN)
        save_button = ft.IconButton(icon=ft.Icons.SAVE, on_click=lambda _: save_task(), icon_color=ft.Colors.YELLOW_500)
        delete_button = ft.IconButton(icon=ft.Icons.DELETE, on_click=lambda e: delete_task(task_id),
                                      icon_color=ft.Colors.RED)

        return ft.Column([
            ft.Row([task_checkbox, task_field, edit_button, save_button, delete_button]),
            created_label
        ], spacing=5, alignment=ft.MainAxisAlignment.START)

    def add_task(_):
        if task_input.value:
            task_id = main_db.add_task(task_input.value)
            load_task()
            task_input.value = ""
            page.update()

    def toggle_task(task_id, is_completed):
        main_db.update_task(task_id, completed=int(is_completed))
        load_task()

    def set_filter(filter_value):
        nonlocal filter_type
        filter_type = filter_value
        load_task()

    def delete_task(task_id):
        main_db.delete_task(task_id)
        load_task()

    def check_length(e):
        if len(task_input.value) > 100:
            page.snack_bar = ft.SnackBar(
                ft.Text("❗ Задача не может превышать 100 символов"),
                bgcolor=ft.Colors.RED
            )
            page.snack_bar.open = True
            page.update()
            task_input.value = task_input.value[:100]
            task_input.update()

    def clear_completed(_):
        main_db.delete_completed_tasks()
        load_task()

    task_input = ft.TextField(label='Введите задачу', expand=True, max_length=100, on_change=check_length)
    add_button = ft.ElevatedButton("ADD", on_click=add_task)

    filter_buttons = ft.Row(controls=[
        ft.ElevatedButton("Все", on_click=lambda e: set_filter('all')),
        ft.ElevatedButton('Завершенные', on_click=lambda e: set_filter("completed")),
        ft.ElevatedButton('Незавершенные', on_click=lambda e: set_filter('uncompleted'))
    ], alignment=ft.MainAxisAlignment.SPACE_EVENLY)

    clear_completed_button = ft.ElevatedButton(
    "Очистить выполненные",
    on_click=clear_completed,
    color=ft.Colors.WHITE,
    bgcolor=ft.Colors.RED
    )

    page.add(ft.Column([
    ft.Row([task_input, add_button], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
    filter_buttons,
    clear_completed_button,
    task_list
    ]))

    load_task()

if __name__ == "__main__":
    main_db.init_db()
    ft.app(target=main)