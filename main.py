import flet as ft
import json
import random

TEMPLATE_PADRAO = {
    "items": [
        {"text": "Participante 1", "weight": 3},
        {"text": "Participante 2", "weight": 1},
        {"text": "Participante 3", "weight": 2},
    ]
}


def main(page: ft.Page):
    page.title = "Sorteador Proporcional"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 620
    page.window.height = 780
    page.padding = 30

    dados_carregados = []

    # --- Componentes de UI ---
    titulo = ft.Text("Sorteador de Fichas", size=30, weight=ft.FontWeight.BOLD)
    subtitulo = ft.Text(
        "Carregue um arquivo JSON ou baixe o modelo pronto para preencher",
        size=12,
        color=ft.Colors.GREY_600,
    )

    lista_view = ft.ListView(expand=True, spacing=8, padding=10)

    tipo_sorteio = ft.RadioGroup(
        value="ponderado",
        content=ft.Row([
            ft.Radio(value="ponderado", label="Ponderado (Usa pesos)"),
            ft.Radio(value="normal", label="Normal (Chance igual)"),
        ]),
    )

    resultado_texto = ft.Text(
        "",
        size=32,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.BLUE_700,
        text_align=ft.TextAlign.CENTER,
    )

    container_resultado = ft.Container(
        content=resultado_texto,
        alignment=ft.alignment.center,
        padding=25,
        bgcolor=ft.Colors.YELLOW_100,
        border=ft.border.all(2, ft.Colors.YELLOW_700),
        border_radius=15,
        opacity=0,
        animate_opacity=300,
    )

    stats_texto = ft.Text("Nenhum arquivo carregado", italic=True, color=ft.Colors.GREY_700)

    def mostrar_snack(texto: str, cor: str):
        page.open(ft.SnackBar(ft.Text(texto), bgcolor=cor))

    def atualizar_lista():
        lista_view.controls.clear()
        if not dados_carregados:
            page.update()
            return

        total_fichas = sum(item["fichas"] for item in dados_carregados)

        for item in dados_carregados:
            fichas = item["fichas"]
            chance = (fichas / total_fichas * 100) if total_fichas > 0 else 0
            lista_view.controls.append(
                ft.ListTile(
                    leading=ft.Icon(ft.Icons.PERSON),
                    title=ft.Text(item["nome"]),
                    trailing=ft.Text(
                        f"{fichas:g} fichas ({chance:.1f}%)",
                        weight=ft.FontWeight.BOLD,
                    ),
                    bgcolor=ft.Colors.WHITE,
                )
            )
        page.update()

    def resetar_estado(mensagem_stats="Nenhum arquivo carregado"):
        nonlocal dados_carregados
        dados_carregados = []
        btn_sortear.disabled = True
        stats_texto.value = mensagem_stats
        container_resultado.opacity = 0
        resultado_texto.value = ""
        atualizar_lista()

    def on_file_result(e: ft.FilePickerResultEvent):
        if not e.files:
            return

        file_path = e.files[0].path
        if not file_path:
            mostrar_snack("Não foi possível acessar o caminho do arquivo.", ft.Colors.RED_700)
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                conteudo_bruto = json.load(f)

            novos_dados = []

            if isinstance(conteudo_bruto, dict) and "items" in conteudo_bruto:
                if not isinstance(conteudo_bruto["items"], list):
                    raise ValueError("A chave 'items' deve ser uma lista.")
                for item in conteudo_bruto["items"]:
                    if not isinstance(item, dict):
                        raise ValueError("Cada item em 'items' deve ser um objeto JSON.")
                    novos_dados.append({
                        "nome": str(item.get("text", "Sem Nome")).strip() or "Sem Nome",
                        "fichas": float(item.get("weight", 1)),
                    })
            elif isinstance(conteudo_bruto, list):
                for item in conteudo_bruto:
                    if not isinstance(item, dict) or "nome" not in item:
                        raise ValueError("Cada item da lista precisa conter a chave 'nome'.")
                    novos_dados.append({
                        "nome": str(item["nome"]).strip() or "Sem Nome",
                        "fichas": float(item.get("fichas", 1)),
                    })
            else:
                raise ValueError("Formato de JSON não reconhecido.")

            if any(item["fichas"] < 0 for item in novos_dados):
                raise ValueError("Não são permitidos valores negativos nas fichas.")

            if not novos_dados:
                resetar_estado("Arquivo vazio")
                mostrar_snack("O arquivo não contém participantes.", ft.Colors.ORANGE_700)
                return

            nonlocal dados_carregados
            dados_carregados = novos_dados
            total_fichas = sum(item["fichas"] for item in dados_carregados)

            btn_sortear.disabled = False
            stats_texto.value = (
                f"Participantes: {len(dados_carregados)} | Total de fichas: {total_fichas:g}"
            )
            container_resultado.opacity = 0
            resultado_texto.value = ""
            atualizar_lista()
            mostrar_snack("Base de dados importada com sucesso!", ft.Colors.GREEN_700)

        except Exception as ex:
            mostrar_snack(f"Erro ao carregar: {ex}", ft.Colors.RED_700)
        page.update()

    def on_save_template(e: ft.FilePickerResultEvent):
        if not e.path:
            return

        caminho = e.path if e.path.lower().endswith(".json") else f"{e.path}.json"
        try:
            with open(caminho, "w", encoding="utf-8") as f:
                json.dump(TEMPLATE_PADRAO, f, indent=2, ensure_ascii=False)
            mostrar_snack(f"Template salvo em: {caminho}", ft.Colors.GREEN_700)
        except Exception as ex:
            mostrar_snack(f"Erro ao salvar template: {ex}", ft.Colors.RED_700)

    import_picker = ft.FilePicker(on_result=on_file_result)
    template_picker = ft.FilePicker(on_result=on_save_template)
    page.overlay.extend([import_picker, template_picker])

    def sortear(e):
        if not dados_carregados:
            return

        try:
            nomes = [item["nome"] for item in dados_carregados]
            if tipo_sorteio.value == "ponderado":
                pesos = [item["fichas"] for item in dados_carregados]
                if sum(pesos) <= 0:
                    raise ValueError("A soma das fichas precisa ser maior que zero.")
                vencedor = random.choices(nomes, weights=pesos, k=1)[0]
            else:
                vencedor = random.choice(nomes)

            resultado_texto.value = vencedor
            container_resultado.opacity = 1
            page.update()
        except Exception as ex:
            mostrar_snack(f"Erro no sorteio: {ex}", ft.Colors.RED_700)

    btn_importar = ft.ElevatedButton(
        "Carregar JSON",
        icon=ft.Icons.UPLOAD_FILE,
        on_click=lambda _: import_picker.pick_files(
            dialog_title="Selecione o arquivo JSON",
            allowed_extensions=["json"],
        ),
    )

    btn_template = ft.OutlinedButton(
        "Baixar Template",
        icon=ft.Icons.DOWNLOAD,
        on_click=lambda _: template_picker.save_file(
            dialog_title="Salvar Template JSON",
            file_name="template_sorteio.json",
            allowed_extensions=["json"],
        ),
    )

    btn_sortear = ft.FilledButton(
        "REALIZAR SORTEIO",
        icon=ft.Icons.CASINO,
        on_click=sortear,
        disabled=True,
        height=55,
        width=260,
    )

    page.add(
        titulo,
        subtitulo,
        ft.Divider(height=10),
        ft.Row([btn_importar, btn_template], spacing=10),
        stats_texto,
        ft.Text("Lista de Participantes:", weight=ft.FontWeight.BOLD),
        ft.Container(
            content=lista_view,
            height=220,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=8,
            bgcolor=ft.Colors.GREY_50,
        ),
        ft.Text("Modo de sorteio:", weight=ft.FontWeight.BOLD),
        tipo_sorteio,
        ft.Divider(height=15),
        ft.Row([btn_sortear], alignment=ft.MainAxisAlignment.CENTER),
        ft.Container(height=10),
        container_resultado,
    )


if __name__ == "__main__":
    ft.app(target=main)