# Pasta de evidências

Coloque aqui:

- `evidencias.json` — gerado por `python manage.py exportar_evidencias` (use `.venv/bin/python` no macOS/Linux ou `.venv\Scripts\python` no Windows) antes do reset da etapa 6;
- `evidencias_pos_reset.json` — gerado com `--saida entrega/evidencias/evidencias_pos_reset.json` depois do reset, com ao menos uma avaliação do Gate;
- `historico_git.txt` — gerado por `python tools/validar_entrega.py --historico`;
- `saidas_terminal.txt` — saída de `python setup_lab.py doctor` (opcional, mas recomendado);
- `capturas/` — capturas de tela opcionais (PNG, até 1 MB cada).

Não edite os arquivos `.json`: o validador confere a impressão digital de cada um.
