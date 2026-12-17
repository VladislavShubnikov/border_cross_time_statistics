@echo off

flake8 analyzer.py
flake8 border_analyze.py
flake8 border_result.py
flake8 border_sys_prompt.py
flake8 build_day_stat.py
flake8 day_stat.py
flake8 day_stat_render.py
flake8 embeddings.py
flake8 log_results.py
flake8 post.py
flake8 post_embeddings.py
flake8 posts_loader.py
flake8 test_analyzer.py
flake8 test_border_analyze.py
flake8 test_embeddings.py
flake8 test_text_scoring.py
flake8 text_scoring.py
flake8 tg_scanner.py

mypy analyzer.py
mypy border_analyze.py
mypy border_result.py
mypy border_sys_prompt.py
mypy build_day_stat.py
mypy day_stat.py
mypy day_stat_render.py
mypy embeddings.py
mypy log_results.py
mypy post.py
mypy post_embeddings.py
mypy posts_loader.py
mypy test_analyzer.py
mypy test_border_analyze.py
mypy test_embeddings.py
mypy test_text_scoring.py
mypy text_scoring.py
mypy tg_scanner.py

ruff check analyzer.py
ruff check border_analyze.py
ruff check border_result.py
ruff check border_sys_prompt.py
ruff check build_day_stat.py
ruff check day_stat.py
ruff check day_stat_render.py
ruff check embeddings.py
ruff check log_results.py
ruff check post.py
ruff check post_embeddings.py
ruff check posts_loader.py
ruff check test_analyzer.py
ruff check test_border_analyze.py
ruff check test_embeddings.py
ruff check test_text_scoring.py
ruff check text_scoring.py
ruff check tg_scanner.py
